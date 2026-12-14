<?php
/**
 * Plugin Name:       Google Reviews Sync (GBP API)
 * Plugin URI:        https://github.com/digitalhulk/google-reviews-sync
 * Description:       Shows your real Google rating, review count and latest reviews. Data is pushed by the free sync script that reads the official Google Business Profile API. No scraping, no paid service. Shortcode: [google_reviews]
 * Version:           1.0.0
 * Requires at least: 5.8
 * Requires PHP:      7.4
 * Author:            DigitalHulk
 * Author URI:        https://github.com/digitalhulk
 * License:           MIT
 * License URI:       https://opensource.org/licenses/MIT
 * Text Domain:       gbp-reviews-sync
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const GBPRS_OPT_DATA = 'gbprs_data';
const GBPRS_OPT_HASH = 'gbprs_key_hash';

/* ---------------------------------------------------------------------------
 * 1. REST endpoint: the sync script POSTs here once a day.
 *    POST /wp-json/gbp-reviews/v1/reviews   header X-GBP-Key: <your key>
 * ------------------------------------------------------------------------ */
add_action( 'rest_api_init', function () {
	register_rest_route( 'gbp-reviews/v1', '/reviews', array(
		'methods'             => 'POST',
		'callback'            => 'gbprs_save',
		'permission_callback' => function ( $req ) {
			$hash = (string) get_option( GBPRS_OPT_HASH, '' );
			$key  = (string) $req->get_header( 'x_gbp_key' );
			return $hash !== '' && $key !== '' && hash_equals( $hash, hash( 'sha256', $key ) );
		},
	) );
} );

function gbprs_save( WP_REST_Request $req ) {
	$in     = (array) $req->get_json_params();
	$rating = isset( $in['rating'] ) ? round( (float) $in['rating'], 1 ) : 0;
	$count  = isset( $in['count'] ) ? (int) $in['count'] : 0;
	if ( $rating < 1 || $rating > 5 || $count < 1 ) {
		return new WP_Error( 'gbprs_bad_data', 'rating must be 1-5 and count > 0', array( 'status' => 400 ) );
	}
	$reviews = array();
	foreach ( array_slice( (array) ( $in['reviews'] ?? array() ), 0, 50 ) as $r ) {
		$r     = (array) $r;
		$name  = sanitize_text_field( $r['name'] ?? '' );
		$text  = sanitize_textarea_field( $r['text'] ?? '' );
		$stars = (int) ( $r['stars'] ?? 0 );
		if ( $name === '' || $text === '' || $stars < 1 || $stars > 5 ) {
			continue;
		}
		$reviews[] = array(
			'name'  => $name,
			'stars' => $stars,
			'date'  => sanitize_text_field( $r['date'] ?? '' ),
			'text'  => $text,
		);
	}
	update_option( GBPRS_OPT_DATA, array(
		'rating'  => $rating,
		'count'   => $count,
		'updated' => sanitize_text_field( $in['updated'] ?? '' ),
		'synced'  => current_time( 'mysql' ),
		'reviews' => $reviews,
	), false );
	gbprs_purge_caches();
	return array( 'ok' => true, 'rating' => $rating, 'count' => $count, 'reviews' => count( $reviews ) );
}

/**
 * Page caches keep showing old reviews unless they are cleared. Call every common one we know;
 * each call does nothing if that plugin is not installed.
 */
function gbprs_purge_caches() {
	do_action( 'litespeed_purge_all' );                                   // LiteSpeed Cache
	if ( function_exists( 'rocket_clean_domain' ) ) { rocket_clean_domain(); }      // WP Rocket
	if ( function_exists( 'wp_cache_clear_cache' ) ) { wp_cache_clear_cache(); }    // WP Super Cache
	if ( function_exists( 'w3tc_flush_all' ) ) { w3tc_flush_all(); }                // W3 Total Cache
	if ( function_exists( 'sg_cachepress_purge_cache' ) ) { sg_cachepress_purge_cache(); } // SiteGround
	do_action( 'breeze_clear_all_cache' );                                // Breeze (Cloudways)
	// Plugins that serve plain HTML files from wp-content/cache/<name>/ (e.g. Airlift).
	foreach ( array( 'airlift' ) as $sub ) {
		$dir = WP_CONTENT_DIR . '/cache/' . $sub;
		if ( is_dir( $dir ) ) {
			$it = new RecursiveIteratorIterator( new RecursiveDirectoryIterator( $dir, FilesystemIterator::SKIP_DOTS ) );
			foreach ( $it as $f ) {
				if ( $f->isFile() ) {
					@unlink( $f->getPathname() );
				}
			}
		}
	}
	if ( ! headers_sent() ) {
		header( 'X-LiteSpeed-Purge: *' );                                   // LiteSpeed server cache
	}
	wp_cache_flush();
}

/* ---------------------------------------------------------------------------
 * 2. Shortcode: [google_reviews count="6" review_url="https://g.page/r/.../review"]
 * ------------------------------------------------------------------------ */
add_shortcode( 'google_reviews', function ( $atts ) {
	$a = shortcode_atts( array(
		'count'      => 6,
		'review_url' => '',
		'title'      => 'What our customers say',
	), $atts, 'google_reviews' );
	$d = get_option( GBPRS_OPT_DATA );
	if ( empty( $d['rating'] ) ) {
		return current_user_can( 'manage_options' ) ? '<p><em>Google Reviews Sync: no data yet. Run the sync script.</em></p>' : '';
	}
	wp_enqueue_style( 'gbprs', plugins_url( 'reviews.css', __FILE__ ), array(), '1.0.0' );
	$stars = function ( $n ) {
		$n = max( 0, min( 5, (float) $n ) );
		return '<span class="gbprs-stars" style="--gbprs-fill:' . esc_attr( $n / 5 * 100 ) . '%" aria-label="' . esc_attr( $n ) . ' out of 5"></span>';
	};
	ob_start();
	?>
	<section class="gbprs">
		<header class="gbprs-head">
			<h3 class="gbprs-title"><?php echo esc_html( $a['title'] ); ?></h3>
			<div class="gbprs-score">
				<strong><?php echo esc_html( number_format( (float) $d['rating'], 1 ) ); ?></strong>
				<?php echo $stars( $d['rating'] ); // phpcs:ignore WordPress.Security.EscapeOutput -- built above with esc_attr. ?>
				<span><?php echo esc_html( number_format_i18n( (int) $d['count'] ) ); ?> Google reviews</span>
			</div>
			<?php if ( $a['review_url'] ) : ?>
				<a class="gbprs-btn" href="<?php echo esc_url( $a['review_url'] ); ?>" target="_blank" rel="noopener">Write a review</a>
			<?php endif; ?>
		</header>
		<div class="gbprs-grid">
			<?php foreach ( array_slice( (array) $d['reviews'], 0, max( 1, (int) $a['count'] ) ) as $r ) : ?>
				<article class="gbprs-card">
					<div class="gbprs-meta">
						<span class="gbprs-avatar" aria-hidden="true"><?php echo esc_html( mb_strtoupper( mb_substr( $r['name'], 0, 1 ) ) ); ?></span>
						<span><strong><?php echo esc_html( $r['name'] ); ?></strong><br><small><?php echo esc_html( $r['date'] ); ?></small></span>
					</div>
					<?php echo $stars( $r['stars'] ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
					<p><?php echo esc_html( $r['text'] ); ?></p>
				</article>
			<?php endforeach; ?>
		</div>
	</section>
	<?php
	return ob_get_clean();
} );

/* ---------------------------------------------------------------------------
 * 3. Settings page: create the secret key and see the last sync.
 * ------------------------------------------------------------------------ */
add_action( 'admin_menu', function () {
	add_options_page( 'Google Reviews Sync', 'Google Reviews Sync', 'manage_options', 'gbp-reviews-sync', 'gbprs_settings_page' );
} );

function gbprs_settings_page() {
	if ( ! current_user_can( 'manage_options' ) ) {
		return;
	}
	$new_key = '';
	if ( isset( $_POST['gbprs_new_key'] ) && check_admin_referer( 'gbprs_new_key' ) ) {
		$new_key = wp_generate_password( 40, false, false );
		update_option( GBPRS_OPT_HASH, hash( 'sha256', $new_key ), false );
	}
	$d    = get_option( GBPRS_OPT_DATA );
	$has  = (bool) get_option( GBPRS_OPT_HASH );
	$url  = rest_url( 'gbp-reviews/v1/reviews' );
	?>
	<div class="wrap">
		<h1>Google Reviews Sync</h1>
		<?php if ( $new_key ) : ?>
			<div class="notice notice-success"><p><strong>Your new key (shown only once, copy it now):</strong></p>
				<p><code style="font-size:15px;user-select:all"><?php echo esc_html( $new_key ); ?></code></p>
				<p>Put it in the sync script settings as <code>GBP_SITE_KEY</code>. Any older key stops working.</p></div>
		<?php endif; ?>
		<h2>1. Secret key</h2>
		<p><?php echo $has ? 'A key is set.' : 'No key yet. Create one so the sync script can send data.'; ?></p>
		<form method="post"><?php wp_nonce_field( 'gbprs_new_key' ); ?>
			<button class="button button-primary" name="gbprs_new_key" value="1"><?php echo $has ? 'Create a new key' : 'Create key'; ?></button>
		</form>
		<h2>2. Sync script settings</h2>
		<p><code>GBP_SITE_URL=<?php echo esc_html( home_url() ); ?></code><br>Endpoint: <code><?php echo esc_html( $url ); ?></code></p>
		<h2>3. Show reviews</h2>
		<p>Add <code>[google_reviews]</code> to any page. Options: <code>count="6"</code>, <code>title="..."</code>, <code>review_url="your Google review link"</code>.</p>
		<h2>Last sync</h2>
		<?php if ( ! empty( $d['rating'] ) ) : ?>
			<p><?php echo esc_html( sprintf( '%s stars from %d reviews, %d review cards stored, received %s.', $d['rating'], $d['count'], count( (array) $d['reviews'] ), $d['synced'] ) ); ?></p>
		<?php else : ?>
			<p>Nothing received yet.</p>
		<?php endif; ?>
	</div>
	<?php
}
