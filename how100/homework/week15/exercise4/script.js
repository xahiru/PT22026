// ==========================================
// GITHUB HOMEPAGE - JAVASCRIPT
// ==========================================


// 1. Smooth Scrolling for Navigation Links

document.querySelectorAll('a[href^="#"]').forEach(link => {

    link.addEventListener("click", function (event) {

        const targetId = this.getAttribute("href");

        if (targetId === "#") {
            event.preventDefault();
            window.scrollTo({
                top: 0,
                behavior: "smooth"
            });
            return;
        }

        const targetElement = document.querySelector(targetId);

        if (targetElement) {
            event.preventDefault();

            targetElement.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });
        }

    });

});


// 2. Sign Up Button Interaction

const signUpButtons = document.querySelectorAll(
    '.sign-up, .btn-primary'
);

signUpButtons.forEach(button => {

    button.addEventListener("click", function (event) {

        event.preventDefault();

        alert(
            "Welcome to the GitHub Homepage Demo!\n\n" +
            "This is an educational practice project. " +
            "It is not the official GitHub registration page."
        );

    });

});


// 3. Sign In Button Interaction

const signInButton = document.querySelector(".sign-in");

if (signInButton) {

    signInButton.addEventListener("click", function (event) {

        event.preventDefault();

        alert(
            "GitHub Sign In Demo\n\n" +
            "This button is part of the educational homepage replica."
        );

    });

}


// 4. Explore GitHub Button

const exploreButton = document.querySelector(".btn-secondary");

if (exploreButton) {

    exploreButton.addEventListener("click", function (event) {

        event.preventDefault();

        const featuresSection = document.querySelector("#products");

        if (featuresSection) {
            featuresSection.scrollIntoView({
                behavior: "smooth"
            });
        }

    });

}


// 5. Feature Card Interaction

const featureCards = document.querySelectorAll(".feature-card");

featureCards.forEach(card => {

    card.addEventListener("click", function () {

        const featureName = this.querySelector("h3").textContent;

        alert(
            "You selected: " + featureName +
            "\n\nThis is a demonstration feature."
        );

    });

});


// 6. Footer Year Update

const copyright = document.querySelector(".copyright");

if (copyright) {

    const currentYear = new Date().getFullYear();

    copyright.textContent =
        "© " + currentYear +
        " GitHub Homepage Educational Practice Project.";

}


// 7. Console Message

console.log("GitHub Homepage JavaScript loaded successfully.");
console.log("All interactive features are ready.");