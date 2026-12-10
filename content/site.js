(() => {
  const dialog = document.querySelector('#image-dialog');
  if (dialog && typeof dialog.showModal === 'function') {
    const image = dialog.querySelector('img');
    const caption = dialog.querySelector('.lightbox-caption');
    const close = dialog.querySelector('button');
    document.querySelectorAll('[data-lightbox]').forEach(link => {
      link.addEventListener('click', event => {
        event.preventDefault();
        image.src = link.href;
        image.alt = link.querySelector('img')?.alt || '';
        caption.textContent = image.alt;
        dialog.showModal();
      });
    });
    close.addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', event => {if (event.target === dialog) dialog.close();});
  }
  document.querySelectorAll('[data-video-src]').forEach(button => {
    button.addEventListener('click', () => {
      const frame = button.parentElement;
      const video = document.createElement('video');
      video.controls = true;
      video.preload = 'metadata';
      video.playsInline = true;
      video.src = button.dataset.videoSrc;
      if (button.dataset.poster) video.poster = button.dataset.poster;
      video.setAttribute('aria-label', button.textContent.trim());
      frame.replaceChildren(video);
      video.focus();
      video.play().catch(() => {});
    }, {once:true});
  });
})();

const pageContents = document.querySelector('.page-toc ol');
if (pageContents) {
    const links = [...pageContents.querySelectorAll('a')];
    const sections = links.map(link => document.querySelector(link.hash));
    function updatePageContents() {
        const activationLine = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
        const sectionTops = sections.map(section => section.getBoundingClientRect().top);
        const last = sectionTops.length - 1;
        const remainingScroll = Math.max(0, document.documentElement.scrollHeight - window.innerHeight - window.scrollY);
        sectionTops[last] = Math.min(sectionTops[last], activationLine + remainingScroll);
        const points = links.map(link => link.offsetTop - links[0].offsetTop);
        let current = 0;
        sectionTops.forEach((top, index) => {
            if (top <= activationLine + 1) current = index;
        });

        let progress = points[current];
        if (current < points.length - 1) {
            const distance = sectionTops[current + 1] - sectionTops[current];
            const traveled = current === 0 && window.scrollY <= 1 ? 0 : activationLine - sectionTops[current];
            const fraction = Math.abs(traveled) <= 1 ? 0 : Math.max(0, Math.min(1, traveled / distance));
            progress += fraction * (points[current + 1] - points[current]);
        }
        pageContents.style.setProperty('--track', points.at(-1) + 'px');
        pageContents.style.setProperty('--progress', progress + 'px');
        links.forEach((link, index) => {
            link.classList.toggle('is-visited', index <= current);
            if (index === current) link.setAttribute('aria-current', 'location');
            else link.removeAttribute('aria-current');
        });
    }
    window.addEventListener('scroll', updatePageContents, { passive: true });
    window.addEventListener('resize', updatePageContents);
    window.addEventListener('load', updatePageContents);
    updatePageContents();
}

const languageSwitch = document.querySelector('.language-switch');
if (languageSwitch) {
    let pendingLanguageNavigation;
    languageSwitch.addEventListener('click', event => {
        const link = event.target.closest('a');
        if (!link || event.button !== 0 || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

        event.preventDefault();
        window.clearTimeout(pendingLanguageNavigation);
        if (link.hasAttribute('aria-current')) {
            delete languageSwitch.dataset.next;
            return;
        }
        languageSwitch.dataset.next = link.lang;
        pendingLanguageNavigation = window.setTimeout(() => window.location.assign(link.href), 180);
    });
    window.addEventListener('pageshow', () => {
        delete languageSwitch.dataset.next;
        window.clearTimeout(pendingLanguageNavigation);
    });
}
