// Efectos de anime en p5.js, con fondo transparente. Cada cuadro depende solo del tiempo t: se puede dibujar en
// cualquier orden y siempre sale igual. Se usa desde fx_render.mjs, o en una pagina con p5 cargado: FX.dibuja(p, o, t).
(function () {
  const TAU = Math.PI * 2;
  const h = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7 + 17.3) * 43758.5453; return x - Math.floor(x); };
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const col = (p, hex, a = 1) => { const c = p.color(hex); c.setAlpha(255 * cl(a)); return c; };
  const mod = (x, m) => ((x % m) + m) % m;
  // Entrada y salida suaves, pero solo si el efecto empieza o acaba a media toma (o.entra, o.sale). Si llega hasta el
  // borde de la toma sigue a tope: asi la lluvia no se apaga y se prende en cada corte.
  const env = (o, t, e = .35, s = .45) => (o.entra ? cl(t / e) : 1) * (o.sale ? cl((o.dur - t) / s) : 1);

  const F = {
    // Lineas de foco: cunas desde el borde hacia un centro. Cambian de dibujo cada dos cuadros, como las de verdad.
    lineas_foco(p, o, t) {
      const { W, H, k } = o, cx = o.x * W, cy = o.y * H, R = Math.hypot(W, H) * .62, n = Math.round(70 + 110 * k), s = o.semilla + Math.floor(t * 12);
      const abre = .30 + .16 * (1 - k), ent = cl((t + 1 / 12) / .25, .5);
      p.noStroke();
      for (let i = 0; i < n; i++) {
        const a = (i + h(i, s) * .9) / n * TAU, w = (.0018 + .011 * h(i, s + 3) ** 2.2) * (1 + k), r0 = R * (abre + .30 * h(i, s + 7)) / ent;
        const ex = W / H > 1 ? 1 : H / W, ey = W / H > 1 ? H / W * 1.25 : 1;
        p.fill(col(p, o.color, .92));
        p.triangle(cx + Math.cos(a) * r0 * ex, cy + Math.sin(a) * r0 * ey,
          cx + Math.cos(a - w) * R * 1.7, cy + Math.sin(a - w) * R * 1.7, cx + Math.cos(a + w) * R * 1.7, cy + Math.sin(a + w) * R * 1.7);
      }
    },
    // Lineas de velocidad: estelas en una direccion. angulo en grados; 180 = el mundo corre hacia la izquierda.
    lineas_velocidad(p, o, t) {
      const { W, H, k } = o, L = Math.hypot(W, H), n = Math.round(26 + 60 * k), v = L * (2.2 + 2.4 * k), e = env(o, t, .15, .2);
      p.push(); p.translate(W / 2, H / 2); p.rotate((o.angulo ?? 180) * Math.PI / 180); p.noStroke();
      for (let i = 0; i < n; i++) {
        const largo = L * (.18 + .5 * h(i, o.semilla + 1)), y = (h(i, o.semilla + 2) - .5) * L, g = H * (.0012 + .0065 * h(i, o.semilla + 3) ** 2);
        const x = mod(h(i, o.semilla + 4) * L * 2 + t * v * (.7 + .6 * h(i, o.semilla + 5)), L * 2) - L;
        p.fill(col(p, o.color, e * (.35 + .6 * h(i, o.semilla + 6))));
        p.triangle(x, y, x - largo, y - g, x - largo, y + g);
      }
      p.pop();
    },
    // Petalos: caen, giran sobre si mismos (se adelgazan de canto) y el viento los mece. Tres capas de profundidad.
    petalos(p, o, t) {
      const { W, H, k } = o, n = Math.round(18 + 60 * k), e = env(o, t, .5, .5);
      p.noStroke();
      for (let i = 0; i < n; i++) {
        const z = h(i, o.semilla) ** 1.6, s = H * (.008 + .026 * z), v = H * (.10 + .22 * z);
        const y = mod(h(i, o.semilla + 1) * H * 1.3 + t * v, H * 1.3) - H * .15;
        const x = mod(h(i, o.semilla + 2) * W * 1.3 - t * W * (.03 + .07 * z) + Math.sin(t * (1 + h(i, 5)) + i) * H * .035, W * 1.3) - W * .15;
        const gira = Math.cos(t * (1.6 + 2.2 * h(i, 6)) + i * 1.7);
        p.push(); p.translate(x, y); p.rotate(i + t * (.5 + h(i, 7))); p.scale(1, .25 + .75 * Math.abs(gira));
        p.fill(col(p, gira > 0 ? o.color : p.lerpColor(p.color(o.color), p.color('#ffffff'), .45).toString('#rrggbb'), e * (.55 + .45 * z)));
        p.beginShape(); // petalo de cerezo, con la muesca en la punta
        p.vertex(0, s); p.bezierVertex(-s * 1.1, s * .35); p.bezierVertex(-s * .8, -s * .85); p.bezierVertex(-s * .2, -s);
        p.vertex(0, -s * .72); p.vertex(s * .2, -s);
        p.bezierVertex(s * .8, -s * .85); p.bezierVertex(s * 1.1, s * .35); p.bezierVertex(0, s);
        p.endShape(p.CLOSE); p.pop();
      }
    },
    // Lluvia: trazos finos en dos capas y anillos en el piso.
    lluvia(p, o, t) {
      const { W, H, k } = o, n = Math.round(90 + 260 * k), e = env(o, t, .3, .3), inc = .16;
      p.noFill(); p.strokeCap(p.ROUND);
      for (let i = 0; i < n; i++) {
        const z = h(i, o.semilla), l = H * (.05 + .13 * z), v = H * (2.0 + 1.6 * z);
        const y = mod(h(i, o.semilla + 1) * H * 1.4 + t * v, H * 1.4) - H * .2, x = mod(h(i, o.semilla + 2) * W * 1.3 - y * inc, W * 1.2) - W * .1;
        p.stroke(col(p, o.color, e * (.12 + .38 * z))); p.strokeWeight(H * (.0007 + .0018 * z)); p.line(x, y, x + l * inc, y - l);
      }
      for (let i = 0; i < n / 5; i++) {
        const c = .45, f = mod(t + h(i, 11) * c, c) / c, vez = Math.floor((t + h(i, 11) * c) / c), x = h(i + vez * 31, 12) * W, y = H * (.82 + .17 * h(i + vez * 17, 13)), r = H * .022 * f;
        p.stroke(col(p, o.color, e * .5 * (1 - f))); p.strokeWeight(H * .0014); p.ellipse(x, y, r * 2, r * .6);
      }
    },
    // Polvo de luz: motas que flotan hacia arriba y respiran. Para calma, magia o recuerdo.
    motas(p, o, t) {
      const { W, H, k } = o, n = Math.round(24 + 70 * k), e = env(o, t, .6, .6);
      p.noStroke();
      for (let i = 0; i < n; i++) {
        const z = h(i, o.semilla), y = H * 1.1 - mod(h(i, o.semilla + 1) * H * 1.2 + t * H * (.02 + .06 * z), H * 1.2), x = h(i, o.semilla + 2) * W + Math.sin(t * .8 + i * 2) * H * .03;
        const r = H * (.002 + .007 * z), a = e * (.35 + .65 * (.5 + .5 * Math.sin(t * (1.5 + 2 * h(i, 8)) + i)));
        for (const [m, q] of [[5, .03], [3.9, .04], [2.9, .07], [2.1, .12], [1.5, .22], [1, .95]]) { p.fill(col(p, o.color, a * q)); p.circle(x, y, r * 2 * m); }
      }
    },
    // Chispas: salen disparadas del centro en t = 0, caen por gravedad y se apagan.
    chispas(p, o, t) {
      const { W, H, k } = o, n = Math.round(22 + 60 * k), cx = o.x * W, cy = o.y * H, vida = Math.min(o.dur, .9);
      p.strokeCap(p.ROUND);
      const pos = (i, u) => { const a = h(i, o.semilla) * TAU, v = H * (.5 + 1.5 * h(i, o.semilla + 1)), f = (1 - Math.exp(-4 * u)) / 4; return [cx + Math.cos(a) * v * f, cy + Math.sin(a) * v * f + H * .55 * u * u]; };
      for (let i = 0; i < n; i++) {
        const m = vida * (.45 + .55 * h(i, 9)); if (t > m) continue;
        const [x1, y1] = pos(i, t), [x0, y0] = pos(i, Math.max(0, t - .05)), a = 1 - t / m;
        p.stroke(col(p, o.color, a)); p.strokeWeight(H * (.002 + .005 * h(i, 10)) * a); p.line(x0, y0, x1, y1);
        p.stroke(col(p, '#ffffff', a)); p.strokeWeight(H * .0016 * a); p.line((x0 + x1) / 2, (y0 + y1) / 2, x1, y1);
      }
    },
    // Cuadro de impacto: tres dibujos (tinta, papel, tinta) con estallido. Dura 0.25 s y se va; ponlo justo en el golpe.
    impacto(p, o, t) {
      const { W, H } = o, d = Math.floor(t * 12); if (d > 2) return;
      const inv = d === 1, papel = inv ? o.tinta : '#ffffff', tinta = inv ? '#ffffff' : o.tinta, cx = o.x * W, cy = o.y * H, R = Math.hypot(W, H);
      p.background(papel); p.noStroke(); p.fill(tinta);
      const n = 34;
      for (let i = 0; i < n; i++) { const a = (i + h(i, d + o.semilla) * .8) / n * TAU, w = .012 + .05 * h(i, d + 5), r = H * (.10 + .16 * h(i, d + 9)); p.triangle(cx + Math.cos(a) * r, cy + Math.sin(a) * r, cx + Math.cos(a - w) * R, cy + Math.sin(a - w) * R, cx + Math.cos(a + w) * R, cy + Math.sin(a + w) * R); }
      p.fill(o.color); p.beginShape();
      for (let i = 0; i < 26; i++) { const a = i / 26 * TAU, r = H * (i % 2 ? .055 : .15 + .11 * h(i, d + 2)); p.vertex(cx + Math.cos(a) * r, cy + Math.sin(a) * r); }
      p.endShape(p.CLOSE);
    },
  };
  // t entra en segundos desde el inicio del efecto. Casi todo se dibuja a doses; la lluvia y el polvo van a unos.
  const A_UNOS = new Set(['lluvia', 'motas', 'chispas']);
  window.FX = {
    tipos: Object.keys(F),
    dibuja(p, o, t) {
      if (!F[o.tipo]) throw new Error('Efecto desconocido: ' + o.tipo + '. Hay: ' + Object.keys(F).join(', '));
      p.clear(); F[o.tipo](p, o, A_UNOS.has(o.tipo) ? t : Math.floor(t * 12 + 1e-6) / 12);
    },
  };
})();
