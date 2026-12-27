import random
W = 500
w = [1] * W  # uniform
# brute force best g
def brute(w):
    W = len(w)
    tot = sum(w)
    best_g, best_c = None, None
    # sample every g? full O(W^2) with W=500 fine here
    for g in range(W):
        c = sum(w[i] * (abs(g - i) // 6) for i in range(W))
        if best_c is None or c < best_c:
            best_c, best_g = c, g
    return best_g, best_c

def fast(w):
    W = len(w)
    pre_w = [[0] * (W + 1) for _ in range(6)]
    pre_iw = [[0] * (W + 1) for _ in range(6)]
    for r in range(6):
        pw = pre_w[r]; pi = pre_iw[r]
        cw = ci = 0
        for i in range(W):
            if i % 6 == r:
                cw += w[i]; ci += w[i] * i
            pw[i + 1] = cw; pi[i + 1] = ci
    tot_w = sum(w)
    tot_iw = sum(i * x for i, x in enumerate(w))
    res = []
    for gidx in range(W):
        c = 0
        for r in range(6):
            sw = pre_w[r][gidx + 1]; siw = pre_iw[r][gidx + 1]
            if sw:
                mod = (gidx - r) % 6
                c += (gidx * sw - siw - mod * sw) // 6
            sw2 = tot_w - sw; siw2 = tot_iw - siw
            if sw2:
                mod = (r - gidx) % 6
                c += (siw2 - gidx * sw2 - mod * sw2) // 6
        res.append(c)
    best = min(range(W), key=lambda g: res[g])
    return best, res[best], res

bg, bc = brute(w)
print("brute", bg, bc)
fg, fc, res = fast(w)
print("fast", fg, fc)
print("cost at 0,249,499:", res[0], res[249], res[499])
# random w
for t in range(3):
    wr = [random.randint(0, 4) for _ in range(W)]
    bg, bc = brute(wr)
    fg, fc, res = fast(wr)
    print("random", t, bg, bc, "|", fg, fc)
