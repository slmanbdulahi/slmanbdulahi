# Zubrify 3D website

The full zubrify.com content in a scroll-driven 3D design: the logo's four blades fall through a basalt canyon to water.

- `dist/` is the finished website. Upload its contents to any static host.
- `src/` holds the styles, page behaviour (`main.js`) and 3D scene (`scene.js`).
- `content/` holds the text and guides taken from zubrify.com.
- `python3 build.py` rebuilds `dist/` and a single-link `preview/`.

Page addresses match the current site. The shop is not included: Shop links go to zubrify.com/store, which runs on WooCommerce.
The enquiry form prepares a message that the visitor sends by WhatsApp or email.

Uses Three.js r170 and Lenis (MIT), and the Outfit and Newsreader fonts (OFL). The 3D scene is original and uses no third-party models.
