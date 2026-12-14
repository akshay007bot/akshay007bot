<?php
/**
 * Plugin Name: Rasoiware email sender
 * Description: Sends store emails (order confirmations, shipping updates) through an SMTP service
 *              configured in infra/.env (e.g. Brevo free plan: 300 emails/day). No settings screen needed.
 */
add_action('phpmailer_init', function ($m) {
    if (!defined('RW_SMTP_HOST') || !RW_SMTP_HOST) return;
    $m->isSMTP();
    $m->Host = RW_SMTP_HOST;
    $m->Port = (int) RW_SMTP_PORT;
    $m->SMTPAuth = true;
    $m->Username = RW_SMTP_USER;
    $m->Password = RW_SMTP_PASS;
    $m->SMTPSecure = ((int) RW_SMTP_PORT === 465) ? 'ssl' : 'tls';
    $m->setFrom(RW_SMTP_FROM, 'Rasoiware', false);
});
add_filter('wp_mail_from', function ($f) { return (defined('RW_SMTP_FROM') && RW_SMTP_FROM) ? RW_SMTP_FROM : $f; });
add_filter('wp_mail_from_name', function () { return 'Rasoiware'; });
