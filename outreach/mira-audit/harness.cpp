// Boundary / strictness cases against the fast checker's i128/i256 predicates.
#include "lower_bound_common.hpp"
#include <cstdio>
using namespace square17lb468292;
static int fails = 0;
static void t(const char* name, bool got, bool want) {
    std::printf("%s %-70s got=%d want=%d\n", got == want ? "ok  " : "FAIL", name, got, want);
    if (got != want) ++fails;
}
static std::int64_t X(std::int64_t v) { return v * ST; }
int main() {
    Point p{10000000, 10000000};
    Box b{X(500000), X(500000), X(1000000), X(1000000), 0, 0, 0};
    t("t=0: point exactly on square edge -> not inside", point_covers_box(p, b), false);
    Box b2{X(500000) + 1, X(500000) + 1, X(1000000), X(1000000), 0, 0, 0};
    t("t=0: centre nudged 1 unit inward -> inside", point_covers_box(p, b2), true);
    Box b3{X(500000) - 1, X(500000) - 1, X(1000000), X(1000000), 0, 0, 0};
    t("t=0: centre nudged 1 unit outward -> not inside", point_covers_box(p, b3), false);
    Box bc{X(500000), X(500000), X(500000), X(500000), 0, 0, 0};
    t("t=0: point exactly on corner -> not inside", point_covers_box(p, bc), false);
    Point p2{20000000, 10000000};
    std::int64_t t34 = std::int64_t(3) << 38;
    Box be{X(1375000), X(1375000), X(1000000), X(1000000), t34, t34, 0};
    t("t=3/4: point exactly on rotated edge -> not inside", point_covers_box(p2, be), false);
    Box be2{X(1375000) + 1, X(1375000) + 1, X(1000000), X(1000000), t34, t34, 0};
    t("t=3/4: centre nudged 1 unit inward -> inside", point_covers_box(p2, be2), true);
    Box bs3{X(1000000), X(1000000) + X(500000), X(1000000), X(1000000), -ST, ST, 0};
    t("dx reaches exactly 0.5, t in [-1,1] -> not inside", point_covers_box(p, bs3), false);
    Box bs4{X(1000000), X(1000000) + X(500000), X(1000000), X(1000000), ST / 2, ST, 0};
    t("dx reaches 0.5, t in [1/2,1] -> inside via 1+u^2", point_covers_box(p, bs4), true);
    Box bi{X(500000), X(500000), X(1000000), X(1000000), 0, 0, 0};
    t("t=0, x=1/2 exactly -> NOT infeasible", box_is_infeasible(bi), false);
    Box bi2{X(500000) - 1, X(500000) - 1, X(1000000), X(1000000), 0, 0, 0};
    t("t=0, x=1/2-1unit -> infeasible", box_is_infeasible(bi2), true);
    Box bi4{X(700000), X(700000), X(1000000), X(1000000), t34, t34, 0};
    t("t=3/4, x=0.7=h exactly -> NOT infeasible", box_is_infeasible(bi4), false);
    Box bi5{X(700000) - 1, X(700000) - 1, X(1000000), X(1000000), t34, t34, 0};
    t("t=3/4, x=0.7-1unit -> infeasible", box_is_infeasible(bi5), true);
    Box bi6{X(500000), X(700000), X(1000000), X(1000000), -t34, t34, 0};
    t("t straddles 0, x1=0.7 -> NOT infeasible", box_is_infeasible(bi6), false);
    // triangles use the global table: the header copy has POINTS[0..1],[4] patched to
    // (0,0),(1e7 or 1e7-1,0),(5e6,5e6) by the build script (see TRI_EDGE macro)
    Box small{X(400000), X(600000), X(100000), X(300000), -ST, ST, 0};
    t("triangle 0 with patched points: side exactly 1 rejected / 1-1e-7 accepted (see build)", triangle_covers_box(0, small), TRI_WANT);
    Box touch{X(400000), X(600000), 0, X(300000), -ST, ST, 0};
    t("centre box corner exactly on triangle edge -> rejected", triangle_covers_box(0, touch), false);
    // overflow probe: hypothetical huge point (1e5 units away); NOT reachable from the shipped constants
    Point huge{1000000000000LL, 1000000000000LL};
    Box root = initial_box();
    std::printf("overflow probe: huge point covers root box? %d (true would be nonsense)\n", (int)point_covers_box(huge, root));
    Point huge2{100000000000LL, 100000000000LL};   // 1e4 units
    std::printf("overflow probe: 1e4-unit point covers root box? %d\n", (int)point_covers_box(huge2, root));
    Point huge3{10000000000LL, 10000000000LL};   // 1e3 units
    std::printf("overflow probe: 1e3-unit point covers root box? %d\n", (int)point_covers_box(huge3, root));
    Point huge4{1000000000LL, 1000000000LL};   // 1e2 units
    std::printf("overflow probe: 1e2-unit point covers root box? %d\n", (int)point_covers_box(huge4, root));
    std::printf("FAILED: %d\n", fails);
    return fails != 0;
}
