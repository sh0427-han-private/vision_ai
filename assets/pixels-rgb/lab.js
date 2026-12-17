const steps = [
  ['공원 사진', '사람은 사진 속 대상과 동작부터 알아봅니다.'],
  ['원본 픽셀 가까이', '같은 사진에서 달리는 사람을 중심으로 원본 160×160픽셀을 봅니다.'],
  ['숫자 배열', '먼저 원본 160×160 영역 전체를 숫자로 표시합니다. 잠시 뒤 같은 배열의 40×40 영역으로 확대합니다.'],
  ['픽셀의 RGB', '숫자 하나가 아니라 같은 위치의 빨강·초록·파랑 세 값을 읽습니다.'],
  ['나란히 펼친 RGB 채널', '세 판에서 가운데가 가리키는 곳은 모두 원본의 같은 위치입니다.'],
  ['다시 합친 색', '같은 위치의 R·G·B를 합치면 원래 색으로 돌아옵니다. 디코딩한 사진은 숫자 배열입니다. Vision AI는 그 숫자에서 단서를 찾습니다.'],

]

function mount(lab) {
  const find = name => lab.querySelector('[data-rgb-' + name + ']')
  const view = find('view')
  let stage = find('canvas')
  const previous = find('prev')
  const next = find('next')
  const notice = find('status')
  const retry = find('retry')
  const actions = [...lab.querySelectorAll('button[data-rgb-action]')]
  const tools = [...lab.querySelectorAll('[data-rgb-tools]')]
  const readout = find('value')
  const brightness = find('brightness')
  let step = 0
  let intro = true
  let token = 0
  let loading = false
  let actor, photoPromise, corePromise, current

  function getPhoto() {
    if (!photoPromise) {
      const photo = new Image()
      photo.src = new URL('./park-1280.png', import.meta.url)
      photoPromise = photo.decode().then(() => photo).catch(error => {
        photoPromise = undefined
        throw error
      })
    }
    return photoPromise
  }

  function syncHeader() {
    lab.dataset.rgbStep = String(step)
    find('count').textContent = (step + 1) + ' / ' + steps.length
    find('title').textContent = steps[step][0]
    find('description').textContent = steps[step][1]
    stage.setAttribute('aria-label', steps[step][0] + ' 시각화')
    previous.disabled = !current || step === 0
    next.disabled = !current || step === steps.length - 1
    stage.tabIndex = current ? 0 : -1
    tools.forEach(tool => { tool.hidden = tool.dataset.rgbTools !== ({ 0: 'scene', 2: 'array', 5: 'blend' }[step]) })
    actions.forEach(button => { button.disabled = !current })
    readout.hidden = !current || step < 3 || step > 5
  }

  function setNotice(message, allowRetry = false) {
    notice.hidden = !message
    notice.textContent = message
    retry.hidden = !allowRetry
  }

  function fail(ticket) {
    if (token !== ticket) return
    current = undefined
    view.removeAttribute('data-renderer')
    setNotice('실습을 불러오지 못했습니다. 위의 사과 그림은 그대로 볼 수 있습니다.', true)
    syncHeader()
  }

  function draw(frame) {
    const starting = !current
    current = frame
    if (starting) {
      setNotice('')
      syncHeader()
    }
    // Frame-derived coordinates only; the renderer owns scale, poses and the animation.
    view.dataset.renderer = frame.mode
    view.dataset.region = frame.region.join(',')
    view.dataset.pose = frame.phase
    view.dataset.motion = frame.travelling ? 'moving' : 'still'
    view.dataset.scale = frame.scale
    view.dataset.rgb = frame.rgb.join(',')
    view.dataset.channelGap = frame.gap
    view.dataset.channels = frame.channels
    view.dataset.numeric = frame.numeric
    for (const action of actions) {
      const type = action.dataset.rgbAction
      const inArray = ['compare', 'fit', 'less', 'more', 'band'].includes(type)
      action.disabled = inArray ? !frame.arrayReady : (['blend', 'tint'].includes(type) && !frame.levelsReady)
      if (type === 'compare') action.setAttribute('aria-pressed', String(frame.photo))
      if (type === 'band') action.setAttribute('aria-pressed', String(Number(action.dataset.band) === frame.band))
      if (type === 'blend') action.textContent = frame.split ? 'RGB 합성' : '채널 펼치기'
      if (type === 'tint') {
        action.hidden = !frame.split
        action.setAttribute('aria-pressed', String(frame.tint))
      }
    }
    find('gain-label').hidden = frame.split
    brightness.disabled = !frame.levelsReady || frame.split
    brightness.value = frame.brightness
    find('gain').value = frame.brightness + '%'
    if (step >= 3 && step <= 5) {
      // In the visible note the sampled values also remain readable without WebGL.
      readout.textContent = 'x ' + frame.xy[0] + ' · y ' + frame.xy[1] + ' · R ' + frame.rgb[0] + ' · G ' + frame.rgb[1] + ' · B ' + frame.rgb[2]
    }
  }

  async function start() {
    if (actor || loading || !lab.open) return
    loading = true
    const opening = ++token
    setNotice('공원 사진의 실제 픽셀을 읽는 중입니다.')
    try {
      const [{ createParkRenderer }, photo] = await Promise.all([
        corePromise ??= import('./park-renderer.js').catch(error => { corePromise = undefined; throw error }),
        getPhoto(),
      ])
      if (opening !== token || !lab.open) return
      actor = createParkRenderer({
        host: view, bg: find('paper'), stage, annot: find('ink'), photo,
        initial: step,
        outlineChannelCells: true,
        onFrame: frame => { if (opening === token) draw(frame) },
        onError: () => fail(opening),
      })
      actor.intro(intro)
    } catch {
      fail(opening)
    } finally {
      if (opening === token) loading = false
    }
  }

  function stop() {
    ++token
    loading = false
    if (actor) {
      actor.destroy()
      // The renderer releases WebGL on destroy. A new set of canvases lets a
      // later re-open acquire a fresh context rather than reusing the lost one.
      for (const name of ['paper', 'canvas', 'ink']) {
        const old = find(name)
        const clean = old.cloneNode(false)
        clean.classList.remove('drag')
        old.replaceWith(clean)
      }
      stage = find('canvas')
      bindStage()
    }
    actor = undefined
    current = undefined
    for (const key of Object.keys(view.dataset)) {
      if (key !== 'rgbView') delete view.dataset[key]
    }
    setNotice('')
    syncHeader()
  }

  function move(delta) {
    const target = step + delta
    if (!actor || !current || target < 0 || target >= steps.length) return
    step = target
    syncHeader()
    actor.moveTo(step)
  }

  previous.addEventListener('click', () => move(-1))
  next.addEventListener('click', () => move(1))
  retry.addEventListener('click', () => { stop(); start() })
  brightness.addEventListener('input', () => actor?.setBrightness(Number(brightness.value)))
  for (const button of actions) {
    button.addEventListener('click', () => {
      if (!actor || !current) return
      switch (button.dataset.rgbAction) {
        case 'intro': intro = !intro; button.setAttribute('aria-pressed', String(intro)); actor.intro(intro); break
        case 'compare': actor.compare(); break
        case 'fit': actor.fit(); break
        case 'less': actor.zoomStep(1 / 1.7); break
        case 'more': actor.zoomStep(1.7); break
        case 'band': actor.channel(Number(button.dataset.band)); break
        case 'blend': actor.blend(); break
        case 'tint': actor.setTint(!current.tint); break
      }
    })
  }
  function bindStage() {
    // The lecture renderer handles wheels over its drawing; in a scrolling
    // study note an unfocused canvas must never intercept page reading.
    stage.addEventListener('wheel', e => {
      if (document.activeElement !== stage) e.stopImmediatePropagation()
    }, { capture: true, passive: true })
    stage.addEventListener('keydown', e => {
      if (!actor || !current || e.altKey || e.ctrlKey || e.metaKey || e.isComposing) return
      const offsets = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }
      if (e.shiftKey && step === 2 && offsets[e.key] && actor.offset(...offsets[e.key])) {
        e.preventDefault()
      } else if (!e.shiftKey && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) {
        e.preventDefault()
        if (!e.repeat) move(e.key === 'ArrowLeft' ? -1 : 1)
      } else if (step === 2 && current.arrayReady && ['+', '=', '-', '_'].includes(e.key)) {
        e.preventDefault()
        actor.zoomStep(['+', '='].includes(e.key) ? 1.7 : 1 / 1.7)
      }
    })
  }
  bindStage()
  lab.addEventListener('toggle', () => { if (lab.open) start(); else stop() })
  function followLink() {
    if (location.hash === '#rgb-3d') {
      lab.open = true
      lab.scrollIntoView({ block: 'start' })
      start()
    }
  }
  window.addEventListener('hashchange', followLink)
  syncHeader()
  followLink()
  if (lab.open) start()
}

const lab = document.getElementById('rgb-3d')
if (lab) mount(lab)
