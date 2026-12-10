'use strict';

const panel = document.querySelector('[data-simulator]');
const canvas = panel.querySelector('canvas');
const ctx = canvas.getContext('2d');
const jointContainer = panel.querySelector('[data-joints]');
const description = panel.querySelector('[data-joint-description]');
const status = panel.querySelector('[data-sim-status]');
const homeButton = panel.querySelector('[data-home]');
const recordButton = panel.querySelector('[data-record]');
const addButton = panel.querySelector('[data-add]');
const playButton = panel.querySelector('[data-play]');
const stopButton = panel.querySelector('[data-stop]');
const names = ['چرخش پایه', 'شانه', 'آرنج', 'خم‌شدن مچ', 'چرخش مچ', 'بازشدن گیره'];
const explanations = [
  'چرخش پایه صفحهٔ حرکت بازو را تغییر می‌دهد.',
  'شانه بخش اول بازو را بالا و پایین می‌برد.',
  'آرنج زاویهٔ بین دو بخش بازو را تغییر می‌دهد.',
  'خم‌شدن مچ زاویهٔ گیره را نسبت به بازو عوض می‌کند.',
  'چرخش مچ، گیره را حول محور خودش می‌چرخاند.',
  'تغییر فاصلهٔ فک‌ها برای گرفتن و رها کردن جسم به کار می‌رود.',
];
const homePose = [0, 10, 30, -15, 0, 25];
const points = [];
const format = new Intl.NumberFormat('fa-IR');
let recording = false;
let frame = null;
let active = 0;

const sliders = names.map((name, index) => {
  const label = document.createElement('label');
  const labelText = document.createElement('span');
  labelText.textContent = name;
  const output = document.createElement('output');
  output.setAttribute('aria-hidden', 'true');
  const slider = document.createElement('input');
  slider.type = 'range';
  slider.min = index === 5 ? 0 : -70;
  slider.max = index === 5 ? 50 : 70;
  slider.dir = 'ltr';
  slider.value = homePose[index];
  label.append(labelText, output, slider);
  jointContainer.append(label);
  const select = () => {
    active = index;
    draw();
  };
  slider.addEventListener('focus', select);
  slider.addEventListener('input', select);
  return { slider, output };
});

function readPose() {
  return sliders.map(({ slider }) => Number(slider.value));
}

function setPose(pose) {
  sliders.forEach(({ slider }, index) => { slider.value = pose[index]; });
  draw();
}

function line(start, end, color, width) {
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(...start);
  ctx.lineTo(...end);
  ctx.stroke();
}

function draw() {
  const pose = readPose();
  sliders.forEach(({ slider, output }, index) => {
    const value = format.format(pose[index]) + '°';
    output.value = value;
    slider.setAttribute('aria-valuetext', value);
  });
  description.textContent = explanations[active];
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  for (let x = 20; x < canvas.width; x += 24) line([x, 0], [x, 480], '#222934', 1);
  for (let y = 16; y < canvas.height; y += 24) line([0, y], [640, y], '#222934', 1);

  const [yaw, shoulder, elbow, wrist, roll, grip] = pose.map(angle => angle * Math.PI / 180);
  const project = ([radius, height, side = 0]) => [
    320 + radius * Math.cos(yaw + .48) - side * Math.sin(yaw + .48),
    380 - height + radius * Math.sin(yaw + .48) * .32 + side * Math.cos(yaw + .48) * .32,
  ];
  const joints = [[0, 30]];
  let angle = shoulder;
  for (const [length, offset] of [[115, 0], [105, elbow], [48, wrist]]) {
    angle += offset;
    const [r, h] = joints.at(-1);
    joints.push([r + Math.sin(angle) * length, h + Math.cos(angle) * length]);
  }
  line([260, 380], [380, 380], active === 0 ? '#ff8a35' : '#8292a8', 16);
  line(project([0, 0]), project(joints[0]), '#8292a8', 12);
  for (let i = 1; i < joints.length; i++) {
    line(project(joints[i - 1]), project(joints[i]), active === i ? '#ff8a35' : '#4ed1ca', 15);
  }
  const [r, h] = joints.at(-1);
  const jawWidth = 6 + grip * 24;
  for (const side of [-1, 1]) {
    const twist = side * jawWidth * Math.sin(roll);
    const depth = side * jawWidth * Math.cos(roll);
    line(project([r, h]), project([r + Math.sin(angle) * 32 + twist, h + Math.cos(angle) * 32, depth]),
      active > 3 ? '#ff8a35' : '#fff1aa', 7);
  }
  joints.forEach(joint => {
    ctx.fillStyle = '#e0edfb';
    ctx.beginPath();
    ctx.arc(...project(joint), 5, 0, 2 * Math.PI);
    ctx.fill();
  });
}

function updateButtons() {
  homeButton.disabled = frame !== null;
  recordButton.disabled = frame !== null;
  recordButton.textContent = recording ? 'پایان ضبط' : 'شروع ضبط';
  addButton.disabled = !recording || points.length >= 30;
  playButton.disabled = recording || !points.length || frame !== null;
  stopButton.disabled = frame === null;
  sliders.forEach(({ slider }) => { slider.disabled = frame !== null; });
}

homeButton.addEventListener('click', () => {
  setPose(homePose);
  status.textContent = 'وضعیت شروع شبیه‌ساز';
});

recordButton.addEventListener('click', () => {
  recording = !recording;
  if (recording) points.length = 0;
  status.textContent = recording ? 'در حال ضبط. هر موقعیت را با «ثبت وضعیت» اضافه کنید.' : 'ضبط پایان یافت.';
  updateButtons();
});

addButton.addEventListener('click', () => {
  points.push(readPose());
  status.textContent = format.format(points.length) + ' موقعیت ثبت شد.';
  updateButtons();
});

function stop(message) {
  cancelAnimationFrame(frame);
  frame = null;
  updateButtons();
  status.textContent = message;
}

stopButton.addEventListener('click', () => stop('بازپخش متوقف شد.'));

playButton.addEventListener('click', () => {
  const path = [readPose(), ...points];
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let start;
  function tick(time) {
    start ??= time;
    const position = (time - start) / 650;
    const index = Math.floor(position);
    if (index >= path.length - 1) {
      setPose(path.at(-1));
      stop('بازپخش پایان یافت.');
      return;
    }
    const progress = reducedMotion ? 0 : position - index;
    setPose(path[index].map((value, joint) =>
      Math.round(value + (path[index + 1][joint] - value) * progress)));
    frame = requestAnimationFrame(tick);
  }
  frame = requestAnimationFrame(tick);
  updateButtons();
  status.textContent = 'در حال بازپخش';
});

if (ctx) {
  panel.hidden = false;
  draw();
}
