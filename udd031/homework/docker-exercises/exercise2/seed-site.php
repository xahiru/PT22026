<?php
/**
 * Creates the Home, About and Contact pages for the WordPress site.
 *
 * Run this inside the WordPress container after finishing the installation
 * in the browser (http://localhost:8082):
 *
 *   docker compose exec -T wordpress php /var/www/html/seed-site.php
 */
require __DIR__ . '/wp-load.php';

if (!is_blog_installed()) {
    echo "WordPress is not installed yet. Finish the installation in the browser first.\n";
    exit(1);
}

$pages = [
    'home' => [
        'title' => 'Home',
        'content' => 'Welcome to my WordPress site. This site was deployed with Docker Compose, using one container for WordPress and one for MySQL.',
    ],
    'about' => [
        'title' => 'About',
        'content' => 'I am Mejbah Uddin, a software engineering student at Yunnan University. I like web development and Docker.',
    ],
    'contact' => [
        'title' => 'Contact',
        'content' => 'Email: mejbahuddin2004@gmail.com. You can also find me on GitHub.',
    ],
];

$ids = [];

foreach ($pages as $slug => $page) {
    $existing = get_page_by_path($slug);

    if ($existing) {
        wp_update_post([
            'ID' => $existing->ID,
            'post_title' => $page['title'],
            'post_content' => $page['content'],
            'post_status' => 'publish',
        ]);
        $ids[$slug] = $existing->ID;
    } else {
        $ids[$slug] = wp_insert_post([
            'post_type' => 'page',
            'post_title' => $page['title'],
            'post_name' => $slug,
            'post_content' => $page['content'],
            'post_status' => 'publish',
        ]);
    }

    echo $page['title'] . " page ready (ID " . $ids[$slug] . ")\n";
}

// Make Home the front page and use clean page URLs.
update_option('show_on_front', 'page');
update_option('page_on_front', $ids['home']);
update_option('blogdescription', 'Student portfolio and notes');
update_option('permalink_structure', '/%postname%/');
flush_rewrite_rules();

// Remove WordPress default sample content.
foreach (['hello-world', 'sample-page', 'privacy-policy'] as $slug) {
    $post = get_page_by_path($slug, OBJECT, ['post', 'page']);
    if ($post) {
        wp_delete_post($post->ID, true);
    }
}

echo "Site seeded successfully.\n";