export type Visit = { name: string; email: string; day: string };

const SITE = "https://plots.example.org";

type Page = { path: string; title: string; description?: string; body: string };

function html(page: Page): string {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${page.title}</title>
${page.description ? `<meta name="description" content="${page.description}">` : ""}
<link rel="canonical" href="${SITE}${page.path}">
<meta property="og:title" content="${page.title}">
<meta property="og:image" content="${SITE}/img/share.png">
<link rel="icon" href="/img/leaf.svg">
<link rel="stylesheet" href="/style.css">
</head>
<body>
<nav><a href="/">Home</a> <a href="/plots">Free plots</a> <a href="/visits">Book a visit</a></nav>
<main>${page.body}</main>
</body>
</html>`;
}

export const home = () => html({
  path: "/",
  title: "Hill Lane allotments",
  description: "Forty plots on Hill Lane. See which are free, and book a visit.",
  body: `<h1>Hill Lane allotments</h1><img src="/img/plots.svg" width="600" height="300"><p>Forty plots, two water taps and one very old apple tree.</p>`,
});

export const plots = () => html({
  path: "/plots",
  title: "Hill Lane allotments",
  body: `<h1>Free plots</h1><div class="card"><h2>Plot 7</h2><p>Half size, in the sun all day. £32 a year.</p></div><div class="card"><h2>Plot 19</h2><p>Full size, with a shed. £64 a year.</p></div>`,
});

export const visit = (problem = "", _typed: Partial<Visit> = {}) => html({
  path: "/plots",
  title: "Book a visit | Hill Lane allotments",
  description: "Choose a day to see the free plots on Hill Lane.",
  body: `<h1>Book a visit</h1>${problem ? `<p class="problem">${problem}</p>` : ""}
<form method="post" action="/visit">
<input name="name" placeholder="Your name">
<input name="email" type="email" placeholder="Your email">
<input name="day" type="date">
<button>Book</button>
</form>`,
});

export const booked = (one: Visit) => html({
  path: "/visit",
  title: "Visit booked | Hill Lane allotments",
  description: "Your visit is booked.",
  body: `<h1>See you on ${one.day}</h1><p>Thanks, ${one.name}. We'll be at the gate at 10.</p>`,
});

export const missing = () => html({
  path: "/",
  title: "Not found | Hill Lane allotments",
  description: "There's no page here.",
  body: `<h1>There's no page here</h1><p><a href="/">Go to the home page</a></p>`,
});
