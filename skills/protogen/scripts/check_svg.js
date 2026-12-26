(spec) => {
    const issues = [];
    const unknown = (id, reason) => ({status: "unverified", issues: [...issues, {id, reason}]});
    const {svg, nodes, edges} = spec || {};
    if (typeof svg !== "string" || !svg.trim() || !Array.isArray(nodes) ||
        !nodes.length || !Array.isArray(edges) || !edges.length)
        return unknown("input", "expected SVG selector, nodes and edges");

    let roots;
    try {
        roots = document.querySelectorAll(svg);
    } catch {
        return unknown(svg, "invalid selector");
    }
    if (roots.length !== 1 || !(roots[0] instanceof SVGSVGElement))
        return unknown(svg, "expected one inline SVG");

    const seen = new Set();
    function lookup(id) {
        if (typeof id !== "string" || !id.trim() || seen.has(id)) return null;
        seen.add(id);
        const matches = document.querySelectorAll("#" + CSS.escape(id));
        const el = matches[0];
        if (matches.length !== 1 || el.id !== id || !(el instanceof SVGGraphicsElement) ||
            el.ownerSVGElement !== roots[0] ||
            !el.checkVisibility?.({checkVisibilityCSS: true, checkOpacity: true})) return null;
        return el;
    }

    const boxes = new Map();
    for (const id of nodes) {
        const node = lookup(id);
        if (!node) return unknown(String(id), "missing, duplicate or hidden node");
        const box = node.getBoundingClientRect();
        if (!(box.width > 0 && box.height > 0)) return unknown(id, "empty node box");
        boxes.set(id, box);
    }

    // Clip the segment's parameter interval against both screen-space axes.
    function hits(a, b, box, dx, dy) {
        let start = 0, end = 1;
        for (const [pos, delta, low, high] of [
            [a.x, b.x - a.x, box.left - dx, box.right + dx],
            [a.y, b.y - a.y, box.top - dy, box.bottom + dy],
        ]) {
            if (delta === 0) {
                if (pos < low || pos > high) return false;
            } else {
                const t = (low - pos) / delta, u = (high - pos) / delta;
                start = Math.max(start, Math.min(t, u));
                end = Math.min(end, Math.max(t, u));
            }
        }
        return start <= end;
    }

    for (const edge of edges) {
        const {id, from, to} = edge || {};
        const line = lookup(id);
        if (!line) return unknown(String(id), "missing, duplicate or hidden edge");
        if (!boxes.has(from) || !boxes.has(to) || from === to)
            return unknown(id, "expected two distinct declared nodes");
        const style = getComputedStyle(line);
        const width = parseFloat(style.strokeWidth);
        if (style.stroke === "none" || !+style.strokeOpacity || !(width > 0) ||
            !style.strokeWidth.endsWith("px") || style.vectorEffect !== "none")
            return unknown(id, "missing or unsupported stroke");

        const m = line.getScreenCTM();
        if (!m || !(m.a * m.d - m.b * m.c)) return unknown(id, "invalid transform");
        let points;
        if (line instanceof SVGLineElement) {
            points = [line.getPointAtLength(0), line.getPointAtLength(line.getTotalLength())];
        } else if (line instanceof SVGPolylineElement && line.animatedPoints.length <= 32) {
            points = Array.from(line.animatedPoints);
        } else {
            return unknown(id, "expected line or polyline with at most 32 points");
        }
        points = points.map(p => p.matrixTransform(m));
        if (points.length < 2 || points.some(p => !Number.isFinite(p.x) || !Number.isFinite(p.y)) ||
            !(line.getTotalLength() > 0)) return unknown(id, "invalid or empty route");

        for (const [point, node, reason] of [[points[0], from, "start misses source"],
                                             [points.at(-1), to, "end misses target"]]) {
            if (!hits(point, point, boxes.get(node), 1, 1)) issues.push({id, node, reason});
        }
        // Project a half stroke onto each screen axis, including viewBox and CSS scale.
        const dx = width * Math.hypot(m.a, m.c) / 2;
        const dy = width * Math.hypot(m.b, m.d) / 2;
        for (const [node, box] of boxes) {
            if (node === from || node === to) continue;
            const i = points.findIndex((p, i) => i > 0 && hits(points[i - 1], p, box, dx, dy));
            if (i > 0) issues.push({id, node, segment: i, reason: "intersects unrelated node box"});
        }
    }
    return {status: issues.length ? "fail" : "pass", issues};
}
