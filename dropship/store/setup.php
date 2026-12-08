<?php
// Called by setup-store.sh through `wp eval-file`. Idempotent.

$biz = [];
foreach (['LEGAL_NAME', 'ADDRESS', 'CITY', 'GSTIN', 'SUPPORT_EMAIL', 'GRIEVANCE_OFFICER'] as $k) {
    $v = getenv($k);
    $biz['{{' . $k . '}}'] = $v ? esc_html($v) : '[' . $k . ' – to be filled]';
}

// ---------- WooCommerce basics: India only, INR, no COD, store hidden ----------
$opts = [
    'woocommerce_currency' => 'INR',
    'woocommerce_currency_pos' => 'left',
    'woocommerce_price_num_decimals' => '0',
    'woocommerce_default_country' => 'IN',
    'woocommerce_allowed_countries' => 'specific',
    'woocommerce_specific_allowed_countries' => ['IN'],
    'woocommerce_ship_to_countries' => '',
    'woocommerce_calc_taxes' => 'no',
    'woocommerce_prices_include_tax' => 'yes',
    'woocommerce_enable_guest_checkout' => 'yes',
    'woocommerce_enable_reviews' => 'yes',
    'woocommerce_review_rating_verification_required' => 'yes', // only real buyers can review
    'woocommerce_coming_soon' => 'yes',                      // NOT public until you approve
    'woocommerce_store_pages_only' => 'no',
    'woocommerce_onboarding_profile' => ['skipped' => true],
    'woocommerce_cod_settings' => ['enabled' => 'no'],
    'woocommerce_bacs_settings' => ['enabled' => 'no'],
    'woocommerce_cheque_settings' => ['enabled' => 'no'],
    'woocommerce_manage_stock' => 'no',
];
foreach ($opts as $k => $v) update_option($k, $v);
$rz = get_option('woocommerce_razorpay_settings', []);
if (empty($rz['key_id'])) { // stays OFF until you add your Razorpay keys and approve
    update_option('woocommerce_razorpay_settings', array_merge((array)$rz, ['enabled' => 'no', 'title' => 'UPI, Cards, NetBanking, Wallets']));
}

// ---------- Free shipping across India ----------
$zone_id = 0;
foreach (WC_Shipping_Zones::get_zones() as $z) if ($z['zone_name'] === 'India') $zone_id = $z['id'];
if (!$zone_id) {
    $zone = new WC_Shipping_Zone();
    $zone->set_zone_name('India');
    $zone->add_location('IN', 'country');
    $zone->save();
    $zone->add_shipping_method('free_shipping');
}

// ---------- Pages ----------
function rw_page($slug, $title, $html, $biz) {
    $p = get_page_by_path($slug);
    $data = ['post_title' => $title, 'post_name' => $slug, 'post_status' => 'publish', 'post_type' => 'page',
             'post_content' => strtr($html, $biz)];
    if ($p) { $data['ID'] = $p->ID; return wp_update_post($data); }
    return wp_insert_post($data);
}
$pages = ['about' => 'About us', 'contact' => 'Contact', 'shipping' => 'Shipping policy',
          'returns' => 'Returns & refunds', 'privacy' => 'Privacy policy', 'terms' => 'Terms & conditions',
          'faq' => 'FAQ', 'track-order' => 'Track your order'];
$ids = [];
foreach ($pages as $slug => $title) $ids[$slug] = rw_page($slug, $title, file_get_contents("/store/pages/$slug.html"), $biz);
update_option('woocommerce_terms_page_id', $ids['terms']);
update_option('wp_page_for_privacy_policy', $ids['privacy']);
foreach (get_posts(['post_type' => 'page', 'name' => 'sample-page', 'numberposts' => 1]) as $sp) wp_delete_post($sp->ID, true);
foreach (get_posts(['post_type' => 'post', 'name' => 'hello-world', 'numberposts' => 1]) as $sp) wp_delete_post($sp->ID, true);

$home = '<!-- wp:group {"className":"rw-hero"} --><div class="wp-block-group rw-hero">'
      . '<!-- wp:heading {"level":1} --><h1>Chai-time things, designed in India</h1><!-- /wp:heading -->'
      . '<!-- wp:paragraph --><p>Original designs on mugs and bottles for people who run on chai. Printed to order in India. Free delivery. Honest prices, no fake "MRP".</p><!-- /wp:paragraph -->'
      . '<!-- wp:buttons --><div class="wp-block-buttons"><!-- wp:button --><div class="wp-block-button"><a class="wp-block-button__link" href="/shop/">Shop the range</a></div><!-- /wp:button --></div><!-- /wp:buttons -->'
      . '</div><!-- /wp:group -->'
      . '<!-- wp:shortcode -->[products limit="6" columns="3"]<!-- /wp:shortcode -->'
      . '<!-- wp:columns {"className":"rw-trust"} --><div class="wp-block-columns rw-trust">'
      . '<!-- wp:column --><div class="wp-block-column"><h3>🚚 Free delivery</h3><p>Printed in 2–3 working days, then usually 2–5 days to you.</p></div><!-- /wp:column -->'
      . '<!-- wp:column --><div class="wp-block-column"><h3>🔒 Secure payment</h3><p>UPI, cards and net-banking via Razorpay.</p></div><!-- /wp:column -->'
      . '<!-- wp:column --><div class="wp-block-column"><h3>↩️ Damage-free promise</h3><p>Damaged or misprinted? Tell us within 7 days for a free replacement.</p></div><!-- /wp:column -->'
      . '</div><!-- /wp:columns -->'
      . '<!-- wp:paragraph {"className":"rw-policies"} --><p class="rw-policies"><a href="/shipping/">Shipping</a> · <a href="/returns/">Returns &amp; refunds</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/about/">About</a> · <a href="/contact/">Contact</a></p><!-- /wp:paragraph -->';
$hid = rw_page('home', 'Home', $home, $biz);
update_option('show_on_front', 'page');
update_option('page_on_front', $hid);

// ---------- Menus ----------
function rw_menu($name, $location, $items) {
    $m = wp_get_nav_menu_object($name);
    $mid = $m ? $m->term_id : wp_create_nav_menu($name);
    foreach (wp_get_nav_menu_items($mid) ?: [] as $it) wp_delete_post($it->ID, true);
    foreach ($items as $title => $pid) wp_update_nav_menu_item($mid, 0, ['menu-item-title' => $title,
        'menu-item-object' => 'page', 'menu-item-object-id' => $pid, 'menu-item-type' => 'post_type', 'menu-item-status' => 'publish']);
    $loc = get_theme_mod('nav_menu_locations', []); $loc[$location] = $mid; set_theme_mod('nav_menu_locations', $loc);
}
rw_menu('Main', 'primary', ['Shop' => wc_get_page_id('shop'), 'FAQ' => $ids['faq'], 'Track order' => $ids['track-order'], 'Contact' => $ids['contact']]);
rw_menu('Policies', 'handheld', ['Shipping' => $ids['shipping'], 'Returns' => $ids['returns'], 'Privacy' => $ids['privacy'], 'Terms' => $ids['terms'], 'About' => $ids['about']]);

// ---------- Brand look (Storefront theme) ----------
foreach (['storefront_heading_color' => '#1F2A2E', 'storefront_text_color' => '#3a4448', 'storefront_accent_color' => '#3F6B4F',
          'storefront_header_background_color' => '#FAF7F2', 'storefront_header_text_color' => '#1F2A2E',
          'storefront_header_link_color' => '#1F2A2E', 'storefront_footer_background_color' => '#1F2A2E',
          'storefront_footer_heading_color' => '#FAF7F2', 'storefront_footer_text_color' => '#E6E1D8',
          'storefront_footer_link_color' => '#E0A526', 'storefront_button_background_color' => '#1F2A2E',
          'storefront_button_text_color' => '#FFFFFF', 'storefront_button_alt_background_color' => '#E0A526',
          'storefront_button_alt_text_color' => '#1F2A2E', 'background_color' => 'FAF7F2'] as $k => $v) set_theme_mod($k, $v);
wp_update_custom_css_post(file_get_contents('/store/brand.css'));

// ---------- Products (saved as DRAFTS: nothing is for sale until you approve) ----------
$cat = term_exists('Chai & drinkware', 'product_cat') ?: wp_insert_term('Chai & drinkware', 'product_cat');
$catid = (int)(is_array($cat) ? $cat['term_id'] : $cat);
$defs = json_decode(file_get_contents('/store/products/products.json'), true);
$map_file = '/config/products.json';
$map = json_decode(file_get_contents($map_file), true);
foreach ($defs as $i => $d) {
    $sku = 'RW-' . str_pad($i + 1, 3, '0', STR_PAD_LEFT);
    $pid = wc_get_product_id_by_sku($sku);
    $p = $pid ? wc_get_product($pid) : new WC_Product_Simple();
    if (!$pid) { $p->set_sku($sku); $p->set_status('draft'); }
    $p->set_name($d['name']);
    $p->set_regular_price($d['price']);
    $p->set_short_description($d['short']);
    $p->set_description($d['description']);
    $p->set_category_ids([$catid]);
    $attr = new WC_Product_Attribute();
    $attr->set_name('Country of origin'); $attr->set_options([$d['origin']]); $attr->set_visible(true);
    $p->set_attributes([$attr]);
    $pid = $p->save();
    foreach ($map['products'] as &$m) if ($m['supplier_handle'] === $d['handle']) { $m['woo_product_id'] = $pid; $m['sell_price_inr'] = (int)$d['price']; }
    unset($m);
    WP_CLI::log("Product $sku saved as #$pid ({$p->get_status()})");
}
file_put_contents($map_file, json_encode($map, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));

// ---------- API key for the ops bot (read/write orders & products; cannot move money) ----------
global $wpdb;
$t = $wpdb->prefix . 'woocommerce_api_keys';
if (!$wpdb->get_var($wpdb->prepare("SELECT key_id FROM $t WHERE description=%s", 'rasoiware-ops'))) {
    $ck = 'ck_' . wc_rand_hash(); $cs = 'cs_' . wc_rand_hash();
    $admin = get_users(['role' => 'administrator', 'number' => 1])[0];
    $wpdb->insert($t, ['user_id' => $admin->ID, 'description' => 'rasoiware-ops', 'permissions' => 'read_write',
        'consumer_key' => wc_api_hash($ck), 'consumer_secret' => $cs, 'truncated_key' => substr($ck, -7)]);
    $old = umask(077);
    file_put_contents('/config/woo-keys.env', "WOO_CONSUMER_KEY=$ck\nWOO_CONSUMER_SECRET=$cs\n");
    umask($old);
    WP_CLI::log('API key created and saved to infra/config/woo-keys.env');
}
WP_CLI::success('Rasoiware store configured (hidden "coming soon" mode, products in draft, payments off).');
