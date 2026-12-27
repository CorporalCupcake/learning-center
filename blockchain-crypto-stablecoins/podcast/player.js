(() => {
  const byId = id => document.getElementById(id);
  const episodes = Array.from(document.querySelectorAll('.episode'));
  const audio = document.querySelector('audio');
  const notice = byId('notice');
  const speed = byId('rate');
  const unit = byId('unit');
  const previous = byId('previous');
  const next = byId('next');
  let current, cues = [], highlighted;

  function browse(value) {
    unit.value = value;
    for (const heading of document.querySelectorAll('[data-group]')) {
      heading.hidden = value !== 'all' && heading.dataset.group !== value;
    }
    for (const episode of episodes) {
      episode.hidden = value !== 'all' && episode.dataset.unit !== value;
    }
  }

  function highlight() {
    const line = cues.findLast(item => Number(item.dataset.time) <= audio.currentTime);
    if (highlighted === line) return;
    highlighted?.classList.remove('active');
    line?.classList.add('active');
    highlighted = line;
  }

  function select(episode, play = false) {
    if (unit.value !== 'all') browse(episode.dataset.unit);
    if (episode !== current) {
      current?.querySelector('.pick').removeAttribute('aria-current');
      current = episode;
      previous.disabled = current === episodes[0];
      next.disabled = current === episodes[episodes.length - 1];
      const link = current.querySelector('.pick');
      const number = link.querySelector('b').textContent;
      const title = link.querySelector('span').textContent;
      link.setAttribute('aria-current', 'true');
      byId('number').textContent = 'Unit ' + current.dataset.unit + ' · Episode ' + number;
      byId('title').textContent = title;
      byId('chapter').href = current.dataset.lesson;
      byId('download').href = link.href;
      byId('download').download = number + '-' + current.dataset.lesson.split('/').pop().replace('.html', '.mp3');
      notice.textContent = '';
      cues = Array.from(current.querySelectorAll('[data-time]'));
      if (audio.src !== link.href) audio.src = link.href;
      audio.playbackRate = Number(speed.value);
      highlight();
      if ('mediaSession' in navigator && window.MediaMetadata) {
        navigator.mediaSession.metadata = new MediaMetadata({title, artist: 'Learning Center', album: 'Stablecoins'});
      }
    }
    if (play) audio.play().catch(error => {
      if (episode === current && error.name !== 'AbortError') notice.textContent = 'Press play to start the episode.';
    });
  }

  // The URL selects a chapter without starting sound on page load.
  function fromLink() {
    const target = episodes.find(item => '#' + item.id === location.hash);
    browse(target ? target.dataset.unit : 'all');
    select(target || episodes[0]);
    if (target) requestAnimationFrame(() => byId('listen').scrollIntoView({block: 'start'}));
  }
  function start(episode) {
    if (!episode) return;
    history.replaceState(null, '', '#' + episode.id);
    select(episode, true);
  }
  unit.addEventListener('change', () => browse(unit.value));
  previous.addEventListener('click', () => start(episodes[episodes.indexOf(current) - 1]));
  next.addEventListener('click', () => start(episodes[episodes.indexOf(current) + 1]));
  episodes.forEach(episode => {
    episode.querySelector('.pick').addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      start(episode);
      byId('listen').scrollIntoView({block: 'nearest'});
    });
  });
  byId('back').addEventListener('click', () => { audio.currentTime = Math.max(0, audio.currentTime - 10); });
  byId('forward').addEventListener('click', () => {
    if (Number.isFinite(audio.duration)) audio.currentTime = Math.min(audio.duration, audio.currentTime + 10);
  });
  speed.addEventListener('change', () => { audio.playbackRate = audio.defaultPlaybackRate = Number(speed.value); });
  audio.addEventListener('timeupdate', highlight);
  audio.addEventListener('playing', () => { notice.textContent = ''; });
  audio.addEventListener('error', () => { notice.textContent = 'Audio unavailable. You can still open the transcript below.'; });
  audio.addEventListener('ended', () => {
    const next = episodes[episodes.indexOf(current) + 1];
    if (next && byId('auto').checked) start(next);
  });
  document.querySelectorAll('.tools, .step, .unit-choice').forEach(control => { control.hidden = false; });
  window.addEventListener('hashchange', fromLink);
  fromLink();
})();
