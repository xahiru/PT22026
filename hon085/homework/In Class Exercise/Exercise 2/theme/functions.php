<?php
defined('ABSPATH') || exit;
add_action('after_setup_theme', function () {
    add_theme_support('title-tag');
    add_theme_support('html5', ['style', 'script']);
    add_post_type_support('page', 'excerpt');
});
add_action('wp_enqueue_scripts', function () {
    wp_enqueue_style('offcampus', get_stylesheet_uri(), [], filemtime(get_stylesheet_directory() . '/style.css'));
});
function weekend_url($slug) {
    $page = get_page_by_path($slug);
    return $page ? get_permalink($page) : home_url('/');
}
