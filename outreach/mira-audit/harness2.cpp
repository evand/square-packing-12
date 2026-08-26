// extra boundary cases for mutants not exercised by harness.cpp; header has triangle 0 = (0,0),(1-1e-7,0),(.5,.5)
#include "lower_bound_common.hpp"
#include <cstdio>
using namespace square17lb468292;
static int fails=0;
static void t(const char* n,bool got,bool want){std::printf("%s %-70s got=%d want=%d\n",got==want?"ok  ":"FAIL",n,got,want);if(got!=want)++fails;}
static std::int64_t X(std::int64_t v){return v*ST;}
int main(){
  std::int64_t t34=std::int64_t(3)<<38;
  Box bmax{X(500000),X(600000),X(1000000),X(1000000),0,t34,0};   // t in [0,3/4]: at t=0 h=1/2<=x, feasible
  t("t in [0,3/4], x in [.5,.6] -> NOT infeasible (feasible at t=0)",box_is_infeasible(bmax),false);
  Box one{X(400000),X(900000),X(50000),X(120000),-ST,ST,0};      // x0-corners (.4,.05),(.4,.12) inside; (.9,.12) outside (y<=1-x fails)
  t("x0-corners inside, (x1,y1) outside triangle -> rejected",triangle_covers_box(0,one),false);
  Box touch{X(400000),X(600000),0,X(300000),-ST,ST,0};
  t("centre box corner exactly on triangle edge -> rejected",triangle_covers_box(0,touch),false);
  Box in{X(400000),X(600000),1,X(300000),-ST,ST,0};
  t("centre box strictly inside -> accepted",triangle_covers_box(0,in),true);
  std::printf("FAILED: %d\n",fails);return fails!=0;}
