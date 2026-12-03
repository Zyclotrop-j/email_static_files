const form = document.querySelector("form");
const status = document.querySelector("#form-status");
const submit = form.querySelector('button[type="submit"]');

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
    status.textContent = "Thanks for your message. It has been sent.";
  } catch (error) {
    status.textContent = error instanceof TypeError
      ? "Unable to reach the contact service. Please try again later."
      : error.message;
  } finally {
    submit.disabled = false;
  }
});
