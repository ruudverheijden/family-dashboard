// Allocate rows or columns based on the actual aspect ratios of decoded previews.
export function wallLayout(ratios, width, height, dynamic = true) {
  if (!ratios.length || !width || !height) return [];
  const gap = 8;
  const candidates = [];
  for (const vertical of [false, true]) {
    const primary = vertical ? height : width;
    const secondary = vertical ? width : height;
    const aspects = ratios.map((ratio) => (dynamic ? (vertical ? 1 / ratio : ratio) : 1));
    for (let mask = 0; mask < 2 ** (ratios.length - 1); mask++) {
      const groups = [[]];
      aspects.forEach((aspect, i) => {
        if (i && mask & (1 << (i - 1))) groups.push([]);
        groups.at(-1).push(aspect);
      });
      const ideals = groups.map(
        (group) => (primary - gap * (group.length + 1)) / group.reduce((a, b) => a + b, 0)
      );
      const available = secondary - gap * (groups.length + 1);
      const scale = available / ideals.reduce((a, b) => a + b, 0);
      let offset = gap;
      let score = 0;
      const boxes = [];
      groups.forEach((group, i) => {
        const extent = ideals[i] * scale;
        let position = gap;
        group.forEach((aspect) => {
          const length = aspect * ideals[i];
          const w = vertical ? extent : length;
          const h = vertical ? length : extent;
          const ratio = ratios[boxes.length];
          const area = Math.min(w, h * ratio) * Math.min(h, w / ratio);
          score += area * Math.min(1, Math.min(w, h) / (Math.min(width, height) * 0.28));
          boxes.push({
            left: `${vertical ? offset : position}px`,
            top: `${vertical ? position : offset}px`,
            width: `${w}px`,
            height: `${h}px`
          });
          position += length + gap;
        });
        offset += extent + gap;
      });
      // Fixed mode prefers a regular grid independent of photo dimensions.
      candidates.push({ boxes, score: dynamic ? score : -Math.abs(Math.log(scale)) });
    }
  }
  candidates.sort((a, b) => b.score - a.score);
  return candidates[0].boxes;
}
