<?php
// Only run this from the command line in the WordPress container.
if (PHP_SAPI !== 'cli') exit(1);
$mode = $argv[1] ?? 'install';
if (!in_array($mode, ['install','check','reset-password'], true)) exit(2);
$_SERVER['HTTP_HOST'] = '127.0.0.1:8082';
$_SERVER['SERVER_PORT'] = 8082;
$_SERVER['SERVER_PROTOCOL'] = 'HTTP/1.1';
$_SERVER['REQUEST_URI'] = '/';
$_SERVER['PHP_SELF'] = '/index.php';
$_SERVER['REQUEST_METHOD'] = 'GET';
$_SERVER['SERVER_NAME'] = '127.0.0.1';
$_SERVER['REMOTE_ADDR'] = '127.0.0.1';
define('WP_INSTALLING', true);
define('WP_HTTP_BLOCK_EXTERNAL', true);
require '/var/www/html/wp-load.php';
require_once ABSPATH . 'wp-admin/includes/upgrade.php';
function stop_setup($message) {
    fwrite(STDERR, $message . PHP_EOL);
    exit(1);
}
add_filter('pre_wp_mail', '__return_true');
if (!is_blog_installed()) {
    if ($mode !== 'install') stop_setup('Run the install command first.');
    $result = wp_install('Off Campus', 'journaladmin', 'journal@example.test', false, '', wp_generate_password(32));
    if (empty($result['user_id'])) stop_setup('WordPress installation failed.');
    // Remove the default example content on a new site only.
    foreach (get_posts(['post_type'=>['page','post'],'post_status'=>'publish','numberposts'=>-1]) as $post) {
        wp_delete_post($post->ID, true);
    }
    update_option('timezone_string', 'Asia/Shanghai');
    update_option('blogdescription', 'Weekend notes from Kunming');
    update_option('permalink_structure', '');
}
$admin = get_user_by('login', 'journaladmin');
if (!$admin) stop_setup('This volume belongs to a different site.');
if ($mode === 'reset-password') {
    $password = wp_generate_password(24, false);
    wp_set_password($password, $admin->ID);
    echo "journaladmin  ", $password, PHP_EOL;
    exit;
}
$pages = [
    'home' => ['Home', 'A weekend in Kunming', 'When the laptop closes, I like to head outside. Here are two ways I spend a free afternoon in my university city.',
        'Choose a quiet walk by the water or a game with friends. Both fit between a morning of study and an evening back on campus.'],
    'lake-walk' => ['Lake walk', 'A slow lap of Green Lake', 'On a busy study day, a circuit of Green Lake is a good excuse to put my phone away and look up.',
        'I start at the edge of the water and follow the path until I find a bench in the shade. I give myself ten minutes to sketch the reflections, then cross a bridge and finish the loop. For a short outing, bring water and a notebook.'],
    'match-day' => ['Match day', 'An afternoon on the pitch', 'Football was part of my life in Afghanistan. In Kunming, a ball and a few classmates are enough to get another match going.',
        'We choose two captains, mark the goals and play short rounds so everyone gets a turn. If the pitch is busy, we take a volleyball instead. The best part is the conversation on the walk back.']
];
if ($mode === 'install') {
    if (!wp_get_theme('offcampus')->exists()) stop_setup('Check the theme mount.');
    switch_theme('offcampus');
    foreach ($pages as $slug => [$title,$heading,$intro,$body]) {
        if (get_page_by_path($slug)) continue;
        $id = wp_insert_post([
            'post_type'=>'page', 'post_status'=>'publish', 'post_name'=>$slug,
            'post_title'=>$title, 'post_author'=>$admin->ID, 'post_excerpt'=>$intro,
            'post_content'=>"<h1>$heading</h1>\n<p>$intro</p>\n<p>$body</p>",
            'comment_status'=>'closed'
        ], true);
        if (is_wp_error($id)) stop_setup($id->get_error_message());
    }
    update_option('show_on_front', 'page');
    update_option('page_on_front', get_page_by_path('home')->ID);
}
global $wpdb;
echo 'Connected to MySQL ', $wpdb->db_version(), ' / ', DB_NAME, PHP_EOL;
foreach (array_keys($pages) as $slug) {
    $p = get_page_by_path($slug);
    if (!$p || $p->post_status !== 'publish') stop_setup("Missing published page: $slug");
    echo $p->ID, '  ', $p->post_title, '  ', substr(hash('sha256',$p->post_content),0,16), PHP_EOL;
}
if (get_stylesheet() !== 'offcampus') stop_setup('Off Campus is not active.');
