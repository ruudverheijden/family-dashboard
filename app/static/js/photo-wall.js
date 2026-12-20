// A print includes a white border and the space occupied by its rotated corners.
function printGeometry(ratio, angle, hasCaption) {
  const border = Math.min(ratio, 1) * 0.025;
  const caption = hasCaption ? Math.min(ratio, 1) * 0.095 : 0;
  const width = ratio + 2 * border;
  const height = 1 + 2 * border + caption;
  const radians = (angle * Math.PI) / 180;
  const cos = Math.abs(Math.cos(radians));
  const sin = Math.abs(Math.sin(radians));
  return {
    width,
    height,
    border,
    caption,
    angle,
    boundsWidth: width * cos + height * sin,
    boundsHeight: width * sin + height * cos
  };
}

// Fit the complete rotated print inside a layout area, retaining its original aspect ratio.
function fitPrint(print, left, top, width, height) {
  const scale = Math.min(width / print.boundsWidth, height / print.boundsHeight);
  const w = print.width * scale;
  const h = print.height * scale;
  return {
    left: `${left + (width - w) / 2}px`,
    top: `${top + (height - h) / 2}px`,
    width: `${w}px`,
    height: `${h}px`,
    borderWidth: `${print.border * scale}px`,
    captionHeight: `${print.caption * scale}px`,
    rotate: `${print.angle}deg`
  };
}

// Use some of the unused space in alternating directions, within each layout band.
function stagger(index, slack, span) {
  return (index % 2 ? 1 : -1) * Math.min(slack * 0.28, span * 0.12);
}

export function wallLayout(ratios, width, height, dynamic = true, angles = [], captions = []) {
  if (!ratios.length || !width || !height) return [];
  const gap = Math.min(24, Math.min(width, height) * 0.024);
  const prints = ratios.map((ratio, i) => printGeometry(ratio, angles[i] ?? 0, captions[i]));
  let best;
  for (const vertical of [false, true]) {
    const primary = vertical ? height : width;
    const secondary = vertical ? width : height;
    const aspects = prints.map((print) => {
      const aspect = print.boundsWidth / print.boundsHeight;
      return dynamic ? (vertical ? 1 / aspect : aspect) : 1;
    });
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
      const totalExtent = ideals.reduce((a, b) => a + b, 0);
      const naturalScale = available / totalExtent;
      const scale = Math.min(1, naturalScale);
      const secondarySlack = Math.max(0, available - scale * totalExtent);
      // Give each row or column its own share of the free space, so no prints cross bands.
      const bandSlack = dynamic ? secondarySlack / groups.length : 0;
      let offset = gap + (dynamic ? bandSlack : secondarySlack) / 2;
      let score = 0;
      const boxes = [];
      groups.forEach((group, i) => {
        const extent = ideals[i] * scale;
        const primarySlack = (primary - gap * (group.length + 1)) * (1 - scale);
        // The last horizontal row moves right of center, away from the bottom-left controls.
        const groupIndex = vertical ? i : groups.length - i;
        const groupShift =
          dynamic && groups.length > 1 ? stagger(groupIndex, primarySlack, primary) : 0;
        let position = gap + primarySlack / 2 + groupShift;
        group.forEach((aspect, j) => {
          const length = aspect * extent;
          const w = vertical ? extent : length;
          const h = vertical ? length : extent;
          const print = prints[boxes.length];
          const fit = Math.min(w / print.boundsWidth, h / print.boundsHeight);
          const photoWidth = (print.width - 2 * print.border) * fit;
          const photoHeight = (print.height - 2 * print.border - print.caption) * fit;
          // Diminishing returns prevent one large print from crowding out the others.
          score += Math.log(photoWidth * photoHeight);
          // A vertical stack ends on the right, leaving room for the controls at bottom left.
          const printIndex = vertical ? group.length - j : j;
          const printShift = group.length > 1 ? stagger(i + printIndex, bandSlack, secondary) : 0;
          const crossPosition = offset + printShift;
          boxes.push(
            fitPrint(
              print,
              vertical ? crossPosition : position,
              vertical ? position : crossPosition,
              w,
              h
            )
          );
          position += length + gap;
        });
        offset += extent + gap + bandSlack;
      });
      // Fixed mode prefers regular cell centers independent of the photos.
      if (!dynamic) score = -Math.abs(Math.log(naturalScale));
      if (!best || score > best.score) best = { boxes, score };
    }
  }
  return best.boxes;
}
