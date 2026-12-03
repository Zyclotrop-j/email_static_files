function initializeContactPage() {
    const form = document.querySelector("form");
    const status = document.querySelector("#form-status");
    const submit = form.querySelector('button[type="submit"]');
    const ownerName = document.querySelector("#owner-name");
    const representativeName = document.querySelector("#representative-name");
    const locationDetails = document.querySelector("#location");
    const contactDetails = document.querySelector("#contact-details");
    const revealOwnerButton = document.querySelector("#reveal-owner");
    // Client-side obfuscation is only a deterrent; page visitors can still recover this information.
    const encodedOwnerName = "SmFubmV"+String.fromCharCode(122)+"IE1pbmdyYW0=";
    const encodedEmailAddress = "Y29udGF"+"jdEBqYW5u"+String.fromCharCode(122).toUpperCase()+"XMub"+"WluZ3JhbS5uZXQ=";
    const encodedLocation = String.fromCharCode(81)+"UNULCBB"+"dXN0cmFsaWE=";
    const humanActivityEvents = ["pointermove", "pointerdown", "touchstart", "keydown", "wheel"];
    let revealTimer;

    function stopListeningForHumanActivity() {
      for (const eventName of humanActivityEvents) {
        document.removeEventListener(eventName, startRevealAfterHumanActivity);
      }
    }

    function revealOwner() {
      if (!ownerName.hidden) {
        return;
      }

      stopListeningForHumanActivity();
      window.clearTimeout(revealTimer);

      const name = atob(encodedOwnerName);
      const email = atob(encodedEmailAddress);
      ownerName.textContent = `${name} (private individual)`;
      ownerName.hidden = false;
      representativeName.textContent = name;
      representativeName.hidden = false;
      locationDetails.textContent = atob(encodedLocation);
      locationDetails.hidden = false;

      const emailLink = document.createElement("a");
      emailLink.href = `mailto:${email}`;
      emailLink.textContent = email;
      const formLink = document.createElement("a");
      formLink.href = "#contact-form";
      formLink.textContent = "Contact form";
      contactDetails.append(emailLink, document.createTextNode(" · "), formLink);
      contactDetails.hidden = false;

      revealOwnerButton.textContent = "Owner and contact information shown";
      revealOwnerButton.disabled = true;
      revealOwnerButton.setAttribute("aria-expanded", "true");
      revealOwnerButton.hidden = true;
    }

    function startRevealAfterHumanActivity(event) {
      if (!event.isTrusted || !ownerName.hidden || revealTimer !== undefined) {
        return;
      }

      stopListeningForHumanActivity();
      revealTimer = window.setTimeout(revealOwner, 2500);
    }

    revealOwnerButton.addEventListener("click", (event) => {
      if (event.isTrusted) {
        revealOwner();
      }
    });
    for (const eventName of humanActivityEvents) {
      document.addEventListener(eventName, startRevealAfterHumanActivity, { passive: true });
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      status.textContent = "Sending…";
      submit.disabled = true;

      try {
        const response = await fetch(form.action, {
          method: form.method,
          headers: {
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"
          },
          body: new URLSearchParams(new FormData(form))
        });
        let result;
        try {
          result = await response.json();
        } catch {
          throw new Error("The contact service returned an invalid response. Please try again later.");
        }

        if (!response.ok || result?.data?.success !== true) {
          throw new Error("The message could not be sent. Please try again.");
        }
        form.reset();
        form.hidden = true;
        status.textContent = "Thanks for your message. It has been sent.";
      } catch (error) {
        status.textContent = error instanceof TypeError
          ? "Unable to reach the contact service. Please try again later."
          : error.message;
      } finally {
        submit.disabled = false;
      }
    });
}

if (document.readyState === "complete") {
  initializeContactPage();
} else {
  window.addEventListener("load", initializeContactPage, { once: true });
}
