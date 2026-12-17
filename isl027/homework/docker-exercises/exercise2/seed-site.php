<?php
$_SERVER['HTTP_HOST'] = '127.0.0.1:8082';
$_SERVER['REQUEST_URI'] = '/';

require '/var/www/html/wp-load.php';

if (!is_blog_installed()) {
    exit(1);
}

$admin = get_user_by('login', 'portfolio_admin');

if (!$admin) {
    exit(1);
}

wp_set_current_user($admin->ID);

$nav = '<p><a href="/">Home</a> | <a href="/?pagename=about">About</a> | <a href="/?pagename=projects">Projects</a></p>';

$pages = [
    'home' => [
        'Home',
        '<h2>Building technology. Solving problems.</h2>
        <p>Welcome to my technology portfolio. Explore software engineering, machine learning and intelligent systems.</p>'
    ],
    'about' => [
        'About',
        '<h2>About me</h2>
        <p>I am a software engineering student interested in Python, databases, web development, Docker and artificial intelligence.</p>'
    ],
    'projects' => [
        'Projects',
        '<h2>Selected projects</h2>
        <h3>EduPredict</h3>
        <p>Student performance prediction using machine learning.</p>
        <h3>CourseHub</h3>
        <p>A Docker Compose course registration system.</p>
        <h3>LabReserve</h3>
        <p>Laboratory equipment reservation and maintenance management.</p>'
    ]
];

$ids = [];

foreach ($pages as $slug => [$title, $body]) {
    $existing = get_page_by_path($slug, OBJECT, 'page');

    if ($existing) {
        $id = $existing->ID;

        if ($existing->post_status !== 'publish') {
            fwrite(STDERR, "Existing page not published: $slug\n");
            exit(1);
        }
    } else {
        $id = wp_insert_post([
            'post_title' => $title,
            'post_name' => $slug,
            'post_content' => $nav . $body,
            'post_type' => 'page',
            'post_status' => 'publish',
            'post_author' => $admin->ID
        ], true);

        if (is_wp_error($id) || !$id) {
            fwrite(STDERR, "Page creation failed: $slug\n");
            exit(1);
        }
    }

    $ids[$slug] = $id;

    echo "PASS - Published page: $title (ID $id)\n";
}

update_option('page_on_front', $ids['home']);
update_option('show_on_front', 'page');
update_option('blog_public', 0);

if ((int) $wpdb->get_var('SELECT 1') !== 1) {
    exit(1);
}

echo "PASS - WordPress database connection\n";
