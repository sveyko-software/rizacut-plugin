# The RizaCut page on sveiko.com

`site/2d/` is served at **https://sveiko.com/2d/** (English at `/2d/rizacut/`,
Ukrainian at `/2d/rizacut/uk/`). It is a static page in the look of the
`/3d/` pages: it uses their stylesheet (`/3d/style.css`), favicon and footer
script (the operator's name for the copyright line), and links their
Impressum and Datenschutz pages. `rizacut/page.css` holds the few additions.
No third-party requests: the videos are MP4 files next to the page.

```
site/2d/                 → /opt/corbum/sites-www/sveiko-2d/   (Caddy: /srv/sites/sveiko-2d)
├── sitemap.xml
└── rizacut/
    ├── index.html       English
    ├── uk/index.html    Ukrainian
    ├── page.css
    ├── img/             pictures
    └── video/           rizacut-en.mp4, rizacut-uk.mp4, poster-en.jpg, poster-uk.jpg
```

## Once: the Caddy route

The sveiko.com site block lives in the Pimapata repository
(`seller_app/deploy/seller-cockpit.caddy`) and its `deploy.sh` replaces the
file on the server on every Pimapata deploy. So the `/2d/` route must be
committed **there**, not edited on the server:
`deploy/seller-cockpit.caddy.patch` here is the change (route, `/2d` redirects,
`media-src 'self'` for the videos, `Allow: /2d/` and a second `Sitemap:` line
in robots.txt).

1. In the Pimapata repository: `git apply <this repo>/site/deploy/seller-cockpit.caddy.patch`,
   commit, release and deploy as usual (the new route reloads Caddy).
   Copy the page (step below) **before** that deploy, otherwise `/2d/` answers
   "Not found" for a moment.
2. Check: https://sveiko.com/2d/ ends on https://sveiko.com/2d/rizacut/ , the
   page has the `/3d/` look, the Impressum and Datenschutz links work, the
   video plays, https://sveiko.com/robots.txt lists `Allow: /2d/` and both
   sitemaps.
3. In Google Search Console and Bing Webmaster Tools submit
   `https://sveiko.com/2d/sitemap.xml`.

## Every update of the page

*Workstation*, in this repository:

```bash
tar -czf rizacut-site.tgz -C site/2d .
scp rizacut-site.tgz root@your-vps:/tmp/
ssh root@your-vps 'set -e; d=/opt/corbum/sites-www/sveiko-2d; mkdir -p $d; find $d -mindepth 1 -delete; tar -xzf /tmp/rizacut-site.tgz -C $d; chmod -R a+rX $d; rm /tmp/rizacut-site.tgz'
```

With a sudo user, run the same commands with `sudo`. Static files need no
Caddy reload.

## Preview locally

```bash
mkdir -p /tmp/www && cp -r <Pimapata>/site /tmp/www/3d && cp -r site/2d /tmp/www/2d
cd /tmp/www && python -m http.server 8765    # http://localhost:8765/2d/rizacut/
```
