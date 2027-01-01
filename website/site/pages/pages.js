/* The website's About page (/about.html) and board design page (/design.html), and the homepage panel that points at it. README.md */
'use strict';
const REPO = 'https://github.com/v3ai/miata-ecus', VIDEO = 'https://www.youtube.com/shorts/U_OP8xnMZmY';
const PRICE = '$5,000';
const SIZE = 'Boards up to 5 x 5 inches. Bigger boards on request.', TIME = 'Delivered in 1 to 4 weeks, with updates along the way.';
const WHO = 'We design electronics.';                 // the About page's opening line: who we are

const ASK = ['What should the board do?', 'What does it connect to (sensors, motors, USB, a car, ...)?', 'What powers it?', 'Does it have to fit a size or a case?', 'How many do you want to make?', 'When do you need it?'];
const write = (mail) => `mailto:${mail}?subject=${encodeURIComponent('Board design')}&body=${encodeURIComponent(ASK.map((q) => `${q}\n\n`).join('\n'))}`;

const STYLE = `<style>
.bd { padding-block: clamp(32px, 5vw, 72px) clamp(56px, 8vw, 112px); }
.bd-head { display: grid; gap: 24px clamp(32px, 6vw, 96px); align-items: end; }
.bd-head h1 { font-size: clamp(2.5rem, 6vw, 5.5rem); }
.bd-head p { margin: 0; }
.bd-head__copy { display: grid; gap: 24px; justify-items: start; }
.bd-price { font-family: var(--font-heading); font-weight: var(--font-heading-weight); font-size: clamp(1.5rem, 2.6vw, 2.25rem); line-height: 1; }
.bd-pics { list-style: none; margin: clamp(32px, 5vw, 72px) 0 0; padding: 0; display: grid; border: 1px solid currentColor; }
.bd-pics li { display: grid; grid-template-rows: 1fr auto; }
.bd-pics li + li { border-top: 1px solid currentColor; }
.bd-pics img { display: block; width: 100%; aspect-ratio: 1.64; object-fit: contain; }
.bd-pics .fill { object-fit: cover; }
.bd-pics span { padding: 14px 16px; border-top: 1px solid currentColor; }
.bd-pics strong { font-family: var(--font-heading); text-transform: uppercase; }
.bd-note { max-width: 68ch; margin: 16px 0 0; }
.bd-cols { display: grid; gap: 48px clamp(32px, 6vw, 96px); margin-top: clamp(56px, 8vw, 112px); }
.bd h2 { font-size: clamp(1.5rem, 2.6vw, 2.25rem); margin-bottom: 20px; }
.bd-list { list-style: none; margin: 0; padding: 0; border-top: 1px solid currentColor; }
.bd-list li { padding: 14px 0; border-bottom: 1px solid currentColor; }
.bd-steps { list-style: none; counter-reset: s; margin: 0; padding: 0; display: grid; border-top: 1px solid currentColor; }
.bd-steps li { counter-increment: s; padding: 20px 0 24px; border-bottom: 1px solid currentColor; }
.bd-steps h3 { font-size: 1.125rem; margin-bottom: 8px; }
.bd-steps h3::before { content: counter(s) ". "; }
.bd-steps p, .bd .rte p:last-child { margin: 0; }
.bd-section { margin-top: clamp(56px, 8vw, 112px); }
.bd-photo { display: block; width: 100%; height: auto; }
@media (min-width: 800px) {
  .bd-head { grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); }
  .bd-pics { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .bd-pics li + li { border-top: 0; border-left: 1px solid currentColor; }
  .bd-cols { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .bd-cols--about { grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); }
}
@media (min-width: 1000px) {
  .bd-steps { grid-template-columns: repeat(4, minmax(0, 1fr)); border-bottom: 1px solid currentColor; }
  .bd-steps li { border-bottom: 0; padding-right: 24px; }
  .bd-steps li + li { border-left: 1px solid currentColor; padding-left: 24px; }
}
</style>`;

const list = (a) => `<ul class="bd-list">${a.map((l) => `<li>${l}</li>`).join('')}</ul>`;

// buy: the PayPal Payment Link for one design ("design_link" in website/shop/shop.json); without it the buttons open an email
const button = (mail, buy) => (buy ? `<a class="btn" href="${buy}">Buy it now</a>` : `<a class="btn" href="${write(mail)}">Email us your idea</a>`);
const step = (title, text) => `<li><h3>${title}</h3><p>${text}</p></li>`;
const steps = (buy) => (buy ? [
  ['You buy it', 'You pay on PayPal\'s page, by PayPal account or card. Not sure your board fits? Write to us first.'],
  ['You tell us what it does', `PayPal's page asks for it in a few words. Email us the rest: a sketch or a photo helps. If it needs more than ${PRICE} covers, we say so before we start: you agree to a new price or get your money back.`],
  ['We design it', 'You see the schematic first, then the layout, and tell us what to change.'],
] : [
  ['You write to us', 'A few sentences are enough. A sketch, a schematic or a photo helps.'],
  ['We agree on it', `We ask what we need to know, then write down what you get and by when. If it is too much for ${PRICE}, we say so before you pay.`],
  ['You pay, we design', 'You see the schematic first, then the layout, and tell us what to change.'],
]).concat([['You get the files', '1 to 4 weeks for the design. Send the files to any board factory. Have a few made and test them before you order more.']]).map((s) => step(...s)).join('\n');

const design = (mail, buy) => `${STYLE}<div class="page-width bd">
<header class="bd-head"><h1>We will design your circuit board</h1><div class="bd-head__copy">
<p class="bd-price">${PRICE} a board</p>
<p class="lede">Tell us what it has to do. We draw the schematic, lay out the board and give you the files to have it made.</p>
<p>${SIZE} ${TIME}</p>
<div class="btn-row">${button(mail, buy)}</div>
<p class="muted">Or write to <a href="${buy ? write(mail) : `mailto:${mail}`}">${mail}</a></p></div></header>
<ul class="bd-pics">
<li><img src="assets/design-schematic.png" width="1200" height="732" alt="Part of a schematic: a 5 volt power supply"><span><strong>Schematic</strong></span></li>
<li><img src="assets/design-layout-1200.png" width="1200" height="730" alt="The copper tracks and pads of a circuit board layout"><span><strong>Layout</strong></span></li>
<li><img src="assets/design-board.jpg" width="1200" height="732" alt="Render of the board with its parts"><span><strong>The board in 3D</strong></span></li></ul>
<p class="bd-note">All three are our own designs, from our Miata engine computer. The schematic and the layout are from the prototype, which <a href="${VIDEO}">starts and runs a car</a>. The 3D picture is its newest version, not built yet.</p>

<div class="bd-cols"><section><h2>What ${PRICE} covers</h2>${list(['A board of up to 5 x 5 inches', 'The schematic', 'The board layout', 'A parts list with part numbers', 'The files a board factory needs: Gerbers, drill files and part positions', 'The KiCad design files. The design is yours.'])}</section>
<section><h2>What costs extra</h2>${list(['A board bigger than 5 x 5 inches: ask us for a price', 'Making the boards, the parts and shipping', 'Software for the board: we quote it separately', 'A case'])}</section></div>

<section class="bd-section"><h2>How it works</h2><ol class="bd-steps">
${steps(buy)}</ol></section>

<div class="bd-cols"><section><h2>What we work with</h2><div class="rte"><p>Microcontrollers, power supplies, sensor inputs, relay and valve drivers, USB and CAN. Our engine computer has all of them, and <a href="${REPO}">its design files are public</a> if you want to see how we work.</p></div></section>
<section><h2>Questions</h2><div class="faq">
<details><summary>How long does it take?</summary><div class="faq__answer"><p>1 to 4 weeks, depending on the board. We send you updates along the way.</p></div></details>
<details><summary>Can you design a bigger board?</summary><div class="faq__answer"><p>Yes, on request. ${PRICE} covers boards up to 5 x 5 inches. For a bigger one, write to us first for a price.</p></div></details>
<details><summary>Do I need to know electronics?</summary><div class="faq__answer"><p>No. Tell us what the board should do and what it connects to.</p></div></details>
<details><summary>I already have a schematic</summary><div class="faq__answer"><p>Send it. We check it and lay out the board.</p></div></details>
<details><summary>Will my design stay private?</summary><div class="faq__answer"><p>Yes. We publish our own boards, not yours.</p></div></details>
<details><summary>Can you change a board I already have?</summary><div class="faq__answer"><p>Often, if you have its design files. Write to us and we will tell you.</p></div></details></div></section></div>

<section class="bd-section"><h2>What to send us</h2>${list(ASK)}<p style="margin:24px 0 0">${button(mail, buy)}</p>${buy ? `<p class="muted" style="margin:16px 0 0">Or write to <a href="${write(mail)}">${mail}</a></p>` : ''}</section></div>`;

const about = (mail, proto) => `${STYLE}<div class="page-width bd">
<header class="bd-head"><h1>About us</h1><div class="bd-head__copy"><p class="lede">${WHO} Our experience is in general-purpose embedded systems: the small computers built into machines to run them.</p></div></header>
<div class="bd-cols bd-cols--about"><img class="bd-photo" src="assets/render-assembly-9697-1200.jpg" width="1200" height="780" alt="Render of our new 1996–97 Miata engine computer">
<div class="rte"><h2>What we make</h2>
<p>Plug-in engine computers for the 1989–2005 Mazda Miata. The picture shows our newest one, drawn from its board files. The prototype before it <a href="${VIDEO}">starts and runs a 1996–97 car</a>.${proto ? ' The new one has not been built yet, and nothing is for sale.' : ''}</p>
<p>It is an embedded system like any other: a processor, power supplies, sensor inputs, drivers for valves and relays, USB, and the software that ties them together.</p>
<p>It runs <a href="https://rusefi.com/">rusEFI</a>, an open-source engine controller. <a href="${REPO}">Our board designs are public too</a>.</p>
<h2>What we can make for you</h2>
<p>We also design boards for other people, for any use: ${PRICE} a board.</p>
<p><a class="btn" href="design.html">Board design</a></p>
<h2>Write to us</h2>
<p><a href="mailto:${mail}">${mail}</a></p></div></div></div>`;

// homepage panel
const panel = () => `<section class="section scheme-invert" id="design"><div class="page-width split split--reverse">
<div class="split__media"><img src="assets/design-layout-1200.png" srcset="assets/design-layout-1200.png 1200w, assets/design-layout-2400.png 2400w" sizes="(min-width: 990px) 58vw, 100vw" width="1200" height="730" loading="lazy" style="filter:invert(1);height:auto" alt="The copper tracks and pads of our engine computer's main board"></div>
<div class="split__copy"><h2 class="h2">Need a board of your own?</h2><div class="rte"><p>We design circuit boards for other people too, for any use: ${PRICE} a board. Tell us what it has to do, and you get the design files, ready to have made.</p></div>
<div class="btn-row"><a class="btn" href="design.html">Board design</a></div></div></div></section>`;

module.exports = {
  design, about, panel,
  bar: `Your custom board design for ${PRICE}`,
  DESIGN: `We will design your circuit board for ${PRICE}: schematic, layout, parts list and the files to have it made. Tell us what it has to do.`,
  ABOUT: 'Singularity Boards designs electronics and embedded systems: plug-in engine computers for the Miata, and circuit boards for other people.',
};
