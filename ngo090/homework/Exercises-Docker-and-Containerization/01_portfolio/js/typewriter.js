window.addEventListener("DOMContentLoaded", () => {
  const words = ["Web Developer", "Web Designer", "UI/UX Designer", "Graphic Designer", "Script Writer"];
  const textElement = document.getElementById("animated-text");

  let wordIndex = 0;
  let charIndex = 0;
  let isDeleting = false;

  const typingSpeed = 150;
  const deletingSpeed = 75;
  const pause = 1000;

  function typeWriter() {
    const currentWord = words[wordIndex];

    if (!isDeleting) {
      textElement.textContent = currentWord.slice(0, charIndex + 1);
      charIndex++;

      if (charIndex === currentWord.length) {
        isDeleting = true;
        setTimeout(typeWriter, pause);
      } else {
        setTimeout(typeWriter, typingSpeed);
      }
    } else {
      textElement.textContent = currentWord.slice(0, charIndex - 1);
      charIndex--;

      if (charIndex === 0) {
        isDeleting = false;
        wordIndex = (wordIndex + 1) % words.length;
        setTimeout(typeWriter, typingSpeed);
      } else {
        setTimeout(typeWriter, deletingSpeed);
      }
    }
  }

  typeWriter();
});
