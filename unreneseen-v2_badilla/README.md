# Unreneseen

A simple social media prototype made with only HTML, CSS and JavaScript. No backend, database or API.
Everything is saved in the browser with localStorage.

## How to run
Open `index.html` in your browser. Then sign up, log in, and make a post.

## Folder structure
```
.
├── index.html          home page
├── pages/
│   ├── login.html      log in
│   ├── signup.html     make an account
│   ├── feed.html       main feed (post, like, delete)
│   ├── profile.html    see and edit your profile
│   ├── privacy.html    what we store + delete account
│   └── about.html      about us
├── src/
│   ├── css/style.css   all the styles
│   └── js/main.js      all the javascript
└── assets/img/         images (empty for now)
```

## How it works
- `main.js` is used by every page. Each page has `data-page="..."` in its `<body>` tag so the script knows which code to run.
- Users and posts are saved in `localStorage`. The logged-in user is saved in `sessionStorage`, so closing the tab logs you out.
- Passwords are hashed with SHA-256 before saving. This is not very secure (no salt), it is only for the prototype.
- Post text is escaped in `safe()` so people can't inject HTML.
- Pages that need login (feed, profile, privacy) send you to the login page if you aren't logged in.

## Known problems / limitations
- Data is only in your own browser, so other people can't see your posts.
- Likes just count up (one person can like many times).
- No images, search, comments or messages.
- Password hashing is simple, not production-level.

## Ideas for later
Image posts, comments, a follow system, limiting one like per person, better design.

---

## Version 2: built with the course slides (webdev1, webdev2, webdev3)
This version uses the HTML and CSS topics from the class presentations. Where each one is used:

| Topic from the slides | Where it is used |
| --- | --- |
| HTML structure (`<!DOCTYPE>`, `<head>`, `<body>`, tags) | every page |
| Paragraphs `<p>` and headings `<h1>` to `<h6>` | `pages/about.html` uses h1 to h4; other pages use h1 to h3 |
| Ordered list `<ol>` | `index.html` (How it works), `pages/about.html` |
| Unordered list `<ul>` | menu on every page, `pages/privacy.html`, `pages/about.html` |
| Image `<img>` | logo on the home page and in the menu |
| `<div>` | cards on the home page, posts in the feed |
| Anchor `<a>` with `href` | menu links; `#how`, `#mission`, `#limits` jump links with `id` |
| Inline CSS (`style="..."`) | green text in `pages/privacy.html` |
| Internal CSS (`<style>` in `<head>`) | red delete box in `pages/privacy.html` |
| External CSS (`<link>`) | `src/css/style.css` on every page |
| Text styling (color, font-size, font-family, text-align) | `style.css` |
| Box model (width, padding, margin) | `.box`, `body`, inputs in `style.css` |
| Flexbox (`display:flex`, `flex-direction`, `justify-content`, `align-items`, `flex-wrap`) | menu, `.cards`, `.row`, forms in `style.css` |

JavaScript (`main.js`) is the same as version 1 and handles login, posts and saving data.
