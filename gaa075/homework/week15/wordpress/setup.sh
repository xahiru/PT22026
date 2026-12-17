set -eu
until [ -s wp-config.php ]; do sleep 2; done
if ! wp core is-installed; then
  wp core install --url=http://localhost:8082 --title="Campus Notes" --admin_user=editor075 \
    --admin_password="$ADMIN_PASSWORD" --admin_email=admin@example.org --skip-email
  wp post delete 2 --force || true
fi
page() {
  id=$(wp post list --post_type=page --name="$1" --field=ID)
  if [ -z "$id" ]; then
    id=$(wp post create --post_type=page --post_status=publish --post_name="$1" \
      --post_title="$2" --post_content="$3" --porcelain)
  fi
  echo "$id"
}
home=$(page home "Study together" '<p>Welcome to Campus Notes, a student guide to our weekly software lab.</p><h2>This week in the lab</h2><p>Package a web page with Nginx, connect WordPress to MySQL and test what survives a restart.</p><p><a href="/?pagename=workshops">Explore workshops →</a> · <a href="/?pagename=about">About the group</a></p>')
page workshops "Workshops" '<h2>Tuesday · Web foundations</h2><p>Bring a portfolio page and serve it from a container on your laptop.</p><h2>Thursday · Data persistence</h2><p>Create a database record and check it again after rebuilding your stack.</p>'
page about "About the group" '<p>We are software engineering students sharing practical notes from the containerization lab.</p><p>Visit our weekly workshops to compare solutions and practice debugging together.</p>'
wp option update page_on_front "$home"
wp option update show_on_front page
