/* ═════════════════════════════════════════════
   ClearValue — main.js
   ═════════════════════════════════════════════ */

// ── Custom Cursor
(function initCursor() {
  if (window.matchMedia("(max-width: 768px)").matches) return;

  const cursor     = document.getElementById("cursor");
  const cursorRing = document.getElementById("cursorRing");
  if (!cursor || !cursorRing) return;

  let mx = 0, my = 0, rx = 0, ry = 0;

  document.addEventListener("mousemove", (e) => {
    mx = e.clientX; my = e.clientY;
    cursor.style.left = mx + "px";
    cursor.style.top  = my + "px";
  });

  (function animRing() {
    rx += (mx - rx) * 0.12;
    ry += (my - ry) * 0.12;
    cursorRing.style.left = rx + "px";
    cursorRing.style.top  = ry + "px";
    requestAnimationFrame(animRing);
  })();

  document.querySelectorAll("a, button, .service-card, .value-card, .teaser-card, .team-card").forEach((el) => {
    el.addEventListener("mouseenter", () => {
      cursor.style.transform     = "translate(-50%,-50%) scale(2.5)";
      cursor.style.background    = "rgba(244,121,32,0.7)";
      cursorRing.style.transform = "translate(-50%,-50%) scale(1.5)";
    });
    el.addEventListener("mouseleave", () => {
      cursor.style.transform     = "translate(-50%,-50%) scale(1)";
      cursor.style.background    = "var(--orange)";
      cursorRing.style.transform = "translate(-50%,-50%) scale(1)";
    });
  });
})();

// ── Sticky nav + back-to-top
(function initScroll() {
  const nav     = document.getElementById("nav");
  const backTop = document.getElementById("backTop");
  window.addEventListener("scroll", () => {
    const y = window.scrollY;
    if (nav)     nav.classList.toggle("scrolled", y > 60);
    if (backTop) backTop.classList.toggle("visible", y > 400);
  });
})();

// ── Scroll Reveal
(function initReveal() {
  const els = document.querySelectorAll(".reveal, .reveal-left, .reveal-right");
  if (!els.length) return;
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          e.target.classList.add("visible");
          observer.unobserve(e.target);
        }
      });
    },
    { threshold: 0.12, rootMargin: "0px 0px -50px 0px" }
  );
  els.forEach((el) => observer.observe(el));
})();

// ── Mobile menu toggle
(function initMobile() {
  const hamburger  = document.getElementById("hamburger");
  const mobileMenu = document.getElementById("mobileMenu");
  if (!hamburger || !mobileMenu) return;

  hamburger.addEventListener("click", () => {
    hamburger.classList.toggle("open");
    mobileMenu.classList.toggle("open");
  });

  document.querySelectorAll(".mobile-link").forEach((link) => {
    link.addEventListener("click", () => {
      hamburger.classList.remove("open");
      mobileMenu.classList.remove("open");
    });
  });
})();

// ── Contact Form (only on /contact)
(function initContactForm() {
  const form = document.getElementById("contactForm");
  if (!form) return;

  const btn = document.getElementById("submitBtn");
  const msg = document.getElementById("formMessage");

  function setMessage(text, type) {
    msg.textContent = text;
    msg.className = "form-message " + type;
  }

  function validate() {
    const fields = ["name", "email", "message"];
    let valid = true;
    fields.forEach((id) => {
      const el = document.getElementById(id);
      if (!el.value.trim() || (el.minLength && el.value.trim().length < el.minLength)) {
        el.classList.add("error");
        valid = false;
      } else {
        el.classList.remove("error");
      }
    });
    const email = document.getElementById("email");
    if (email.value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) {
      email.classList.add("error");
      valid = false;
    }
    return valid;
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!validate()) {
      setMessage("Please fill out the required fields correctly.", "error");
      return;
    }

    btn.disabled = true;
    btn.textContent = "Sending...";
    setMessage("", "");

    const payload = {
      name:    document.getElementById("name").value.trim(),
      email:   document.getElementById("email").value.trim(),
      phone:   document.getElementById("phone").value.trim(),
      service: document.getElementById("service").value,
      message: document.getElementById("message").value.trim(),
    };

    try {
      const res = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();

      if (res.ok && data.status === "success") {
        setMessage(data.message, "success");
        form.reset();
      } else {
        throw new Error(data.detail || "Submission failed");
      }
    } catch (err) {
      console.error("Form submit failed:", err);
      setMessage(
        "Something went wrong. Please try again or call us directly at (732) 895.4688.",
        "error"
      );
    } finally {
      btn.disabled = false;
      btn.textContent = "Send Message →";
    }
  });
})();
