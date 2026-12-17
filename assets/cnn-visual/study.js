import { mountCnn } from './v6.mjs';

const host = document.querySelector('[data-cnn-host]');
if (host) {
  let instance;
  function enter(entries, observer) {
    for (const entry of entries) {
      if (!entry.isIntersecting) {
        instance?.pause()?.catch(() => {});
        continue;
      }
      if (instance) continue;
      instance = mountCnn(host);
      instance.ready.catch(() => {
        instance?.destroy();
        observer?.disconnect();
        host.textContent = '시각화를 불러오지 못했습니다. 아래 합성곱 계산은 계속 볼 수 있습니다.';
      });
    }
  }
  const observer = new IntersectionObserver(enter, {rootMargin:'120px'});
  observer.observe(host);
  addEventListener('pagehide', event => {
    if (!event.persisted) {
      observer.disconnect();
      instance?.destroy();
    }
  });
}
