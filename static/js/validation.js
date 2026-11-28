function validatePinInput(inputEl) {
  const cleaned = inputEl.value.replace(/\D/g, "").slice(0, 6);
  inputEl.value = cleaned;
}

function validateMobileInput(inputEl) {
  const cleaned = inputEl.value.replace(/\D/g, "").slice(0, 10);
  inputEl.value = cleaned;
}

function validateOtpInput(inputEl) {
  const cleaned = inputEl.value.replace(/\D/g, "").slice(0, 4);
  inputEl.value = cleaned;
}
