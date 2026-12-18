<!doctype html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo('charset'); ?>">
<meta name="viewport" content="width=device-width, initial-scale=1">
<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<header>
  <a class="brand" href="<?php echo esc_url(home_url('/')); ?>"><span>✳</span> <?php bloginfo('name'); ?></a>
  <nav aria-label="Site">
    <?php foreach (['home','lake-walk','match-day'] as $slug):
        $item = get_page_by_path($slug);
        if (!$item) continue; ?>
        <a href="<?php echo esc_url(get_permalink($item)); ?>" <?php if (is_page($item->ID)) echo 'aria-current="page"'; ?>><?php echo esc_html($item->post_title); ?></a>
    <?php endforeach; ?>
  </nav>
</header>
<main>
<?php if (have_posts()): the_post(); ?>
  <article>
    <div class="story">
      <div class="tag">Kunming &nbsp; / &nbsp; <?php echo is_front_page() ? 'Weekend guide' : esc_html(get_the_title()); ?></div>
      <?php the_content(); ?>
      <?php $next = is_page('lake-walk') ? 'match-day' : 'lake-walk'; ?>
      <a class="more" href="<?php echo esc_url(weekend_url($next)); ?>"><?php echo $next === 'lake-walk' ? 'Take the lake walk' : 'Join a match'; ?> &nbsp; ↗</a>
    </div>
    <img src="<?php echo esc_url(get_stylesheet_directory_uri() . (is_page('match-day') ? '/ball.svg' : '/park.svg')); ?>" alt="" width="500" height="480">
  </article>
  <section aria-label="More weekend ideas">
    <?php foreach (['lake-walk'=>'01','match-day'=>'02'] as $slug=>$number):
       $page = get_page_by_path($slug);
       if (!$page) continue; ?>
      <a class="option" href="<?php echo esc_url(get_permalink($page)); ?>"><small><?php echo esc_html($number); ?></small>
        <div><strong><?php echo esc_html($page->post_title); ?></strong><p><?php echo esc_html($page->post_excerpt); ?></p></div><span>↗</span></a>
    <?php endforeach; ?>
  </section>
<?php else: ?>
  <h1>Page not found</h1><a href="<?php echo esc_url(home_url('/')); ?>">Go home</a>
<?php endif; ?>
</main>
<footer><span>Honarjo Mohammad Kazim</span><span>Made with WordPress</span></footer>
<?php wp_footer(); ?>
</body></html>
