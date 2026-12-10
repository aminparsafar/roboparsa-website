# ROBO PARSA

Static Persian site for GitHub Pages. Edit shared metadata, navigation and page content in `scripts/build.py`, and the retained RP-01 feature, gallery, video and FAQ sections in `scripts/product-source.inc`. Run `python3 scripts/build.py` from the repository root and commit the generated pages. Add products with a permanent route beneath `products/` and list the route for the sitemap and navigation.

## Publishing and rollback

- GitHub Pages serves the files at the root of `main`.
- Pre-expansion version: `backup/pre-multipage-3cd0134`.
- For a custom domain, point DNS and set the custom domain in GitHub Pages first. Once verified, regenerate with `python3 scripts/build.py --url https://roboparsa.ir/`. Submit `https://roboparsa.ir/sitemap.xml` through the verified Search Console property. On the existing project URL, the sitemap is at `https://aminparsafar.github.io/roboparsa-website/sitemap.xml`. GitHub Pages project paths cannot serve a host-root robots file.
- The web simulator operates entirely in the browser and has no hardware transport.

## Pending first-party materials

- Verified GLB with correct scale, textures and rights to publish. With the licensed model-viewer bundle in `assets/model-viewer.min.js`, generate using `--model assets/rp-01.glb` to enable orbit and zoom.
- Exploded CAD view or component layers with part IDs and release approval, and measured drawings with dimension references and joint limits.
- Original motion recordings with captions or a transcript, plus approved screenshots of the device UI.
- Approved full PDF manual, assembly sequence, connectivity instructions, port roles, measured specifications, and final packing list.
- Public API and release notes if available, approved simulation files, and official support contact.

The existing overview MP4 is a review made from photographs. The available PDF is a quick-start guide.
