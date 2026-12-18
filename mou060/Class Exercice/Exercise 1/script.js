// Navigation active state on scroll
const sections = document.querySelectorAll('section');
const navLinks = document.querySelectorAll('.nav-links a');

window.addEventListener('scroll', () => {
  let current = '';
  
  sections.forEach(section => {
    const sectionTop = section.offsetTop;
    const sectionHeight = section.clientHeight;
    if (pageYOffset >= sectionTop - 200) {
      current = section.getAttribute('id');
    }
  });

  navLinks.forEach(link => {
    link.classList.remove('active');
    if (link.getAttribute('href') === `#${current}`) {
      link.classList.add('active');
    }
  });
});

// Smooth scroll for navigation links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
  anchor.addEventListener('click', function (e) {
    e.preventDefault();
    const target = document.querySelector(this.getAttribute('href'));
    if (target) {
      target.scrollIntoView({ behavior: 'smooth' });
    }
  });
});

// Form validation
const form = document.querySelector('.contact-form');
if (form) {
  form.addEventListener('submit', function(e) {
    const name = form.querySelector('input[name="name"]');
    const email = form.querySelector('input[name="email"]');
    const message = form.querySelector('textarea[name="message"]');
    
    let valid = true;
    
    if (name.value.trim() === '') {
      name.style.borderColor = '#ff0000';
      valid = false;
    } else {
      name.style.borderColor = '';
    }
    
    if (email.value.trim() === '') {
      email.style.borderColor = '#ff0000';
      valid = false;
    } else if (!isValidEmail(email.value)) {
      email.style.borderColor = '#ff0000';
      valid = false;
    } else {
      email.style.borderColor = '';
    }
    
    if (message.value.trim() === '') {
      message.style.borderColor = '#ff0000';
      valid = false;
    } else {
      message.style.borderColor = '';
    }
    
    if (!valid) {
      e.preventDefault();
    }
  });
}

function isValidEmail(email) {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return re.test(email);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
  console.log('Portfolio website loaded successfully');
})