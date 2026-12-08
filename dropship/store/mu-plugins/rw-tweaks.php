<?php
/** Plugin Name: Rasoiware tweaks – clean footer, no generator tag. */
add_filter('storefront_credit_link', '__return_false');
remove_action('wp_head', 'wp_generator');
