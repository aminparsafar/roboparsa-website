/* Load the original MP4 only after the visitor requests playback.
   The source is stored in numbered chunks because of upload size limits. */
document.querySelectorAll('[data-video-parts]').forEach((card) => {
  const video = card.querySelector('video');
  const button = card.querySelector('[data-video-load]');
  const status = card.querySelector('[data-video-status]');
  const count = Number(card.dataset.videoParts);
  const total = Number(card.dataset.videoBytes);
  const base = card.dataset.videoBase;
  let blobUrl;
  button.addEventListener('click', async () => {
    if (button.disabled) return;
    button.disabled = true;
    card.setAttribute('aria-busy', 'true');
    button.textContent = 'در حال آماده‌سازی…';
    status.hidden = false;
    status.textContent = 'در حال دریافت ویدیو…';
    const parts = new Array(count);
    let next = 0;
    let received = 0;
    const controller = new AbortController();
    try {
      const worker = async () => {
        while (next < count) {
          const i = next++;
          const url = base + '/part-' + String(i).padStart(2, '0');
          const response = await fetch(url, { signal: controller.signal });
          if (!response.ok) throw new Error('Video request failed');
          const data = await response.arrayBuffer();
          parts[i] = data;
          received += data.byteLength;
          status.textContent = 'در حال دریافت ویدیو: ' + Math.min(100, Math.floor(received * 100 / total)).toLocaleString('fa-IR') + '٪';
        }
      };
      await Promise.all(Array.from({ length: Math.min(count, 4) }, worker));
      if (received !== total) throw new Error('Incomplete video');
      blobUrl = URL.createObjectURL(new Blob(parts, { type: 'video/mp4' }));
      video.src = blobUrl;
      video.controls = true;
      button.hidden = true;
      status.hidden = true;
      video.play().catch(() => { /* Native play button remains available. */ });
    } catch (error) {
      controller.abort();
      button.disabled = false;
      button.textContent = 'تلاش دوباره';
      status.textContent = 'دریافت ویدیو ناموفق بود. دوباره تلاش کنید.';
    } finally {
      card.removeAttribute('aria-busy');
    }
  });
  window.addEventListener('pagehide', (event) => {
    if (!event.persisted && blobUrl) URL.revokeObjectURL(blobUrl);
  });
});
