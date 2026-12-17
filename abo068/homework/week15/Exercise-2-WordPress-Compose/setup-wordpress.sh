#!/usr/bin/env bash
# Finish the WordPress installation and create the four-page demo website.
# Safe to run more than once: existing pages and the menu are reused.
set -euo pipefail
cd "$(dirname "$0")"

# On Windows Git Bash, keep container paths such as /content/home.html intact.
export MSYS_NO_PATHCONV=1
export MSYS2_ARG_CONV_EXCL="*"

ADMIN_USER="${WP_ADMIN_USER:-ossama}"
ADMIN_PASSWORD="${WP_ADMIN_PASSWORD:-Week15!WordPress}"
ADMIN_EMAIL="${WP_ADMIN_EMAIL:-oussamaabouaazza@gmail.com}"
SITE_URL="${WP_SITE_URL:-http://localhost:8082}"

run_wp() {
  # Pass the wp binary explicitly: the image's entrypoint only auto-detects
  # subcommands when a complete WordPress install is already present.
  docker compose run --rm --no-deps -T --entrypoint wp wpcli "$@"
}

echo "==> Waiting for WordPress to answer..."
for i in $(seq 1 60); do
  # Run curl inside the WordPress container so the check works identically on
  # Windows Git Bash and Linux (the host /dev/null path is not portable).
  if docker compose exec -T wordpress curl -fsS -o /dev/null --max-time 5 http://127.0.0.1/; then
    break
  fi
  sleep 2
  if [ "$i" -eq 60 ]; then
    echo "WordPress did not become available at $SITE_URL" >&2
    exit 1
  fi
done

echo "==> Installing WordPress core (if needed)..."
if ! run_wp core is-installed >/dev/null 2>&1; then
  run_wp core install \
    --url="$SITE_URL" \
    --title="Ossama Abouaazza" \
    --admin_user="$ADMIN_USER" \
    --admin_password="$ADMIN_PASSWORD" \
    --admin_email="$ADMIN_EMAIL" \
    --skip-email
else
  echo "    WordPress is already installed."
fi

ASTRA_VERSION="${ASTRA_VERSION:-4.14.4}"

echo "==> Installing and activating the Astra theme..."
if ! run_wp theme is-installed astra >/dev/null 2>&1; then
  # Download the theme zip first, then install it from the local file. This is
  # more reliable than letting WordPress download it through its HTTP API.
  docker compose run --rm --no-deps -T --entrypoint sh wpcli -c \
    "curl -fsSL https://downloads.wordpress.org/theme/astra.${ASTRA_VERSION}.zip -o /tmp/astra.zip && wp theme install /tmp/astra.zip --activate"
else
  run_wp theme activate astra
fi

run_wp option update blogname "Ossama Abouaazza"
run_wp option update blogdescription "Software Engineering student at Yunnan University"
run_wp option update timezone_string "Asia/Shanghai"
run_wp option update permalink_structure "/%postname%/"

page_id_for() {
  local slug="$1"
  run_wp db query \
    "SELECT ID FROM wp_posts WHERE post_type='page' AND post_status<>'trash' AND post_name='${slug}' ORDER BY ID LIMIT 1" \
    --skip-column-names 2>/dev/null | tr -d '\r' | head -n 1
}

ensure_page() {
  local title="$1" slug="$2" file="$3"
  local id
  id="$(page_id_for "$slug")"
  if [ -z "$id" ]; then
    id="$(run_wp post create "/content/${file}" \
      --post_type=page \
      --post_title="$title" \
      --post_name="$slug" \
      --post_status=publish \
      --porcelain | tr -d '\r' | tail -n 1)"
    echo "    Created page: ${title} (ID ${id})" >&2
  else
    echo "    Page already exists: ${title} (ID ${id})" >&2
  fi
  printf '%s' "$id"
}

echo "==> Creating pages..."
HOME_ID="$(ensure_page "Home" "home" "home.html")"
ABOUT_ID="$(ensure_page "About" "about" "about.html")"
PROJECTS_ID="$(ensure_page "Projects" "projects" "projects.html")"
CONTACT_ID="$(ensure_page "Contact" "contact" "contact.html")"

# Hide duplicate page titles (the page content already starts with an H1) and remove sidebars.
for id in "$HOME_ID" "$ABOUT_ID" "$PROJECTS_ID" "$CONTACT_ID"; do
  run_wp post meta update "$id" site-post-title disabled >/dev/null
  run_wp post meta update "$id" site-sidebar-layout no-sidebar >/dev/null
done

run_wp option update show_on_front page
run_wp option update page_on_front "$HOME_ID"
run_wp rewrite flush --hard

# Remove the default Sample Page so the menu and page list stay clean.
SAMPLE_ID="$(page_id_for "sample-page")"
if [ -n "$SAMPLE_ID" ]; then
  run_wp post delete "$SAMPLE_ID" --force >/dev/null
fi

echo "==> Creating the primary navigation menu..."
MENU_ID="$(run_wp menu list --fields=term_id --format=ids | tr -d '\r' | head -n 1)"
if [ -z "$MENU_ID" ]; then
  MENU_ID="$(run_wp menu create "Primary Menu" --porcelain | tr -d '\r' | tail -n 1)"
  run_wp menu item add-post "$MENU_ID" "$HOME_ID" --title="Home" >/dev/null
  run_wp menu item add-post "$MENU_ID" "$ABOUT_ID" --title="About" >/dev/null
  run_wp menu item add-post "$MENU_ID" "$PROJECTS_ID" --title="Projects" >/dev/null
  run_wp menu item add-post "$MENU_ID" "$CONTACT_ID" --title="Contact" >/dev/null
else
  echo "    Menu already exists (term ID ${MENU_ID})."
fi
run_wp menu location assign "$MENU_ID" primary >/dev/null

echo
echo "WordPress setup complete."
echo "  Website : ${SITE_URL}"
echo "  Admin   : ${SITE_URL}/wp-admin/"
echo "  Username: ${ADMIN_USER}"
echo "  Password: ${ADMIN_PASSWORD}"
