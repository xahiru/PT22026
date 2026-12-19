#!/bin/sh
# Installs WordPress and creates four pages. Safe to run more than once.
set -e
cd "${WP_PATH:-/var/www/html}"

# Wait until WordPress has written its configuration file
n=0
while [ ! -f wp-config.php ]; do
  n=$((n + 1))
  [ "$n" -gt 60 ] && echo "wp-config.php was not created" && exit 1
  sleep 2
done

if ! wp core is-installed 2>/dev/null; then
  wp core install --url="$WP_URL" --title="Wardiya's WordPress Site" \
    --admin_user="$WP_ADMIN_USER" --admin_password="$WP_ADMIN_PASSWORD" \
    --admin_email="admin@example.com" --skip-email
fi

# add_page <slug> <title> <content>
add_page() {
  if [ -z "$(wp post list --post_type=page --name="$1" --post_status=publish --field=ID)" ]; then
    wp post create --post_type=page --post_status=publish \
      --post_name="$1" --post_title="$2" --post_content="$3"
  fi
}

add_page home "Home" "<p>Welcome to my WordPress website. It runs in one Docker container and its database runs in another.</p>"
add_page about "About" "<p>My name is Driouach Wardiya. I study at the School of Software Engineering, Yunnan University.</p>"
add_page services "How It Works" "<p>Docker Compose starts WordPress and MySQL together. Two volumes keep the website files and the database safe when the containers are removed.</p>"
add_page contact "Contact" "<p>GitHub: <a href=\"https://github.com/wardadriouach633-arch\">wardadriouach633-arch</a></p>"

# Use our Home page as the front page
wp option update show_on_front page
wp option update page_on_front "$(wp post list --post_type=page --name=home --post_status=publish --field=ID)"

echo "Published pages:"
wp post list --post_type=page --post_status=publish --fields=ID,post_title,post_name
