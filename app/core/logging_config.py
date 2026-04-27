"""Structured logging with rotating file handlers + critical-error email alerts."""
import logging
import logging.handlers
import sys
import os
import smtplib
from email.mime.text import MIMEText
from pathlib import Path
from datetime import datetime

from app.core.config import settings


class ColorFormatter(logging.Formatter):
    """Add ANSI colors to console output."""
    GREY    = "\x1b[38;5;245m"
    GREEN   = "\x1b[32m"
    YELLOW  = "\x1b[33m"
    RED     = "\x1b[31m"
    BOLD_RED= "\x1b[31;1m"
    RESET   = "\x1b[0m"

    FORMATS = {
        logging.DEBUG:    GREY    + "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s" + RESET,
        logging.INFO:     GREEN   + "%(asctime)s | %(levelname)-8s | " + RESET + "%(name)s | %(message)s",
        logging.WARNING:  YELLOW  + "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s" + RESET,
        logging.ERROR:    RED     + "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s" + RESET,
        logging.CRITICAL: BOLD_RED+ "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s" + RESET,
    }

    def formatException(self, ei):
        etype, evalue, _ = ei
        return f"{etype.__name__}: {evalue}"

    def format(self, record):
        fmt = self.FORMATS.get(record.levelno, self.FORMATS[logging.INFO])
        return logging.Formatter(fmt, datefmt="%Y-%m-%d %H:%M:%S").format(record)


class SafeSMTPHandler(logging.Handler):
    """Sends CRITICAL+ logs to admin via email — fails silently if SMTP unconfigured."""

    def __init__(self, mailhost, port, fromaddr, toaddr, username, password):
        super().__init__()
        self.mailhost = mailhost
        self.port = port
        self.fromaddr = fromaddr
        self.toaddr = toaddr
        self.username = username
        self.password = password

    def emit(self, record):
        if not (self.username and self.password):
            return  # silently skip if SMTP not configured
        try:
            subject = f"[{settings.APP_NAME}] CRITICAL: {record.levelname} in {record.module}"
            body = (
                f"Time     : {datetime.now().isoformat()}\n"
                f"Level    : {record.levelname}\n"
                f"Logger   : {record.name}\n"
                f"Module   : {record.module}\n"
                f"Function : {record.funcName} (line {record.lineno})\n"
                f"\n--- MESSAGE ---\n{self.format(record)}\n"
            )
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"]    = self.fromaddr
            msg["To"]      = self.toaddr

            with smtplib.SMTP(self.mailhost, self.port, timeout=10) as smtp:
                smtp.starttls()
                smtp.login(self.username, self.password)
                smtp.send_message(msg)
        except Exception as e:
            sys.stderr.write(f"[Logger] SMTP alert failed: {e}\n")


def setup_logging():
    """Configure the root logger with console + file + email handlers."""
    log_dir = Path(settings.LOG_DIR)
    log_dir.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger()
    root.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))

    # remove any pre-existing handlers (re-imports during reload)
    for h in list(root.handlers):
        root.removeHandler(h)

    # ── 1. Console handler
    console = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.INFO)
    console.setFormatter(ColorFormatter())
    root.addHandler(console)

    class CompactFormatter(logging.Formatter):
        def formatException(self, ei):
            etype, evalue, _ = ei
            return f"{etype.__name__}: {evalue}"

    plain_fmt = CompactFormatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # ── 2. Daily rotating "all logs" file — keep 15 days
    all_handler = logging.handlers.TimedRotatingFileHandler(
        log_dir / "app.log",
        when="midnight",
        interval=1,
        backupCount=15,
        encoding="utf-8",
    )
    all_handler.setLevel(logging.DEBUG)
    all_handler.setFormatter(plain_fmt)
    root.addHandler(all_handler)

    # ── 3. Daily rotating errors-only file — keep 15 days
    error_handler = logging.handlers.TimedRotatingFileHandler(
        log_dir / "errors.log",
        when="midnight",
        interval=1,
        backupCount=15,
        encoding="utf-8",
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(plain_fmt)
    root.addHandler(error_handler)

    # ── 4. Email handler for CRITICAL only
    if settings.SMTP_USER and settings.SMTP_PASSWORD:
        email_handler = SafeSMTPHandler(
            mailhost=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            fromaddr=settings.SMTP_FROM,
            toaddr=settings.ADMIN_EMAIL,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
        )
        email_handler.setLevel(logging.CRITICAL)
        email_handler.setFormatter(plain_fmt)
        root.addHandler(email_handler)

    # quiet down noisy libraries
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("watchfiles").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
