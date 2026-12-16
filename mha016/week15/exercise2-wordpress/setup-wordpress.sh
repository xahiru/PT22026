#!/usr/bin/env bash
# Exercise 2 - install WordPress and create the site pages with WP-CLI.
# Usage: bash setup-wordpress.sh
set -euo pipefail

cd "$(dirname "$0")"

# Create a local .env from the example on first run (it is git-ignored).
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example"
fi

# Export the variables so this script and Docker Compose see the same values.
set -a
# shellcheck disable=SC1091
source .env
set +a

WP_PORT="${WORDPRESS_PORT:-8081}"
WP_URL="${WP_URL:-http://localhost:${WP_PORT}}"
WP_TITLE="${WP_TITLE:-Mhania Hatim | Student Portfolio}"
WP_TAGLINE="${WP_TAGLINE:-Software Engineering Student at Yunnan University}"
WP_ADMIN_USER="${WP_ADMIN_USER:-mhania}"
WP_ADMIN_PASSWORD="${WP_ADMIN_PASSWORD:-MhaniaWp!2026}"
WP_ADMIN_EMAIL="${WP_ADMIN_EMAIL:-mhania@example.com}"

echo "Starting the WordPress and MySQL containers..."
docker compose up -d

echo "Waiting for WordPress to answer at ${WP_URL} ..."
for _ in $(seq 1 60); do
  if curl -fsS -o /dev/null "${WP_URL}/wp-login.php"; then
    break
  fi
  sleep 2
done

run_wp() {
  docker compose run --rm -T --no-deps wpcli "$@"
}

# --- Install WordPress only once -------------------------------------------
if run_wp core is-installed >/dev/null 2>&1; then
  echo "WordPress is already installed; skipping core install."
else
  echo "Installing WordPress..."
  run_wp core install \
    --url="${WP_URL}" \
    --title="${WP_TITLE}" \
    --admin_user="${WP_ADMIN_USER}" \
    --admin_password="${WP_ADMIN_PASSWORD}" \
    --admin_email="${WP_ADMIN_EMAIL}" \
    --skip-email
fi

# --- Basic site settings ----------------------------------------------------
run_wp option update blogname "${WP_TITLE}" >/dev/null
run_wp option update blogdescription "${WP_TAGLINE}" >/dev/null
run_wp option update timezone_string "Asia/Shanghai" >/dev/null
run_wp rewrite structure '/%postname%/' --hard >/dev/null

# Remove the default "Hello world!" post and "Sample Page" if they exist.
for id in $(run_wp post list --post_type=post,page --name=hello-world --format=ids 2>/dev/null || true); do
  run_wp post delete "${id}" --force >/dev/null
done
for id in $(run_wp post list --post_type=page --name=sample-page --format=ids 2>/dev/null || true); do
  run_wp post delete "${id}" --force >/dev/null
done

# --- Pages ------------------------------------------------------------------
# Create a page only when no page with that slug exists yet.
ensure_page() {
  local slug="$1" title="$2" content="$3"
  local existing
  existing="$(run_wp post list --post_type=page --name="${slug}" --post_status=any --format=ids 2>/dev/null | tr -d '\r\n ')"
  if [ -z "${existing}" ]; then
    echo "Creating page: ${title}"
    run_wp post create \
      --post_type=page \
      --post_status=publish \
      --post_title="${title}" \
      --post_name="${slug}" \
      --post_content="${content}" \
      --porcelain >/dev/null
  else
    echo "Page already exists: ${title}"
  fi
}

ensure_page "home" "Home" \
'<h1>Hello, I am Mhania Hatim</h1><p>I am a Software Engineering student at Yunnan University. This site is my personal portfolio, deployed with WordPress in a Docker container and backed by a separate MySQL container.</p><p>Explore my <strong>About</strong>, <strong>Projects</strong> and <strong>Contact</strong> pages to learn more about my work, or find me on <a href="https://github.com/HATI2-oss">GitHub</a>.</p>'

ensure_page "about" "About" \
'<h2>About me</h2><p>I study Software Engineering at Yunnan University in Kunming, China. I enjoy building web applications from the interface down to the database, and I am currently learning how to package and deploy them with Docker.</p><h3>What I work with</h3><ul><li>Python, Flask and scikit-learn</li><li>PHP and MySQL</li><li>HTML, CSS and JavaScript</li><li>Docker and Docker Compose</li></ul><p>My goal is to become a developer who can design a feature, build it reliably and ship it with confidence.</p>'

ensure_page "projects" "Projects" \
'<h2>Selected projects</h2><h3>Customer Review Classifier</h3><p>A text-classification app that compares TF-IDF + Logistic Regression with DistilBERT on customer reviews.</p><h3>Student Management System</h3><p>A PHP and MySQL CRUD application running in two Docker Compose services with persistent storage.</p><h3>Student Performance Predictor</h3><p>A Flask web application that serves a trained scikit-learn regression model from inside a Docker container.</p><h3>Course Registration Platform</h3><p>A multi-container application with an Nginx frontend, a Flask REST API and a MySQL database.</p>'

ensure_page "contact" "Contact" \
'<h2>Get in touch</h2><p>I am open to internship opportunities, course projects and conversations about software engineering.</p><ul><li><strong>GitHub:</strong> <a href="https://github.com/HATI2-oss">github.com/HATI2-oss</a></li><li><strong>University:</strong> Yunnan University, Kunming, China</li><li><strong>Student ID:</strong> 20243120016</li></ul><p>Thank you for visiting my site.</p>'

# --- Use the Home page as the static front page ------------------------------
HOME_ID="$(run_wp post list --post_type=page --name=home --post_status=any --format=ids 2>/dev/null | tr -d '\r\n ' | awk '{print $1}')"
if [ -n "${HOME_ID}" ]; then
  run_wp option update show_on_front page >/dev/null
  run_wp option update page_on_front "${HOME_ID}" >/dev/null
  echo "Static front page set to the Home page (ID ${HOME_ID})."
fi

echo
echo "WordPress is ready."
echo "  Site:   ${WP_URL}"
echo "  Admin:  ${WP_URL}/wp-admin/"
echo "  User:   ${WP_ADMIN_USER}"
echo "  Pass:   ${WP_ADMIN_PASSWORD}"
echo
run_wp post list --post_type=page --fields=ID,post_name,post_title,post_status --format=table
