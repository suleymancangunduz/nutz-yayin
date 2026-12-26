#include <cairo/cairo.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#define W 1080
#define H 1920
static cairo_surface_t*s;static cairo_t*g;static double IN[3]={.12,.05,.13};
static void c3(double r,double gg,double b){cairo_set_source_rgb(g,r,gg,b);}
static double tw(const char*t,double z){cairo_select_font_face(g,"Poppins",0,1);cairo_set_font_size(g,z);cairo_text_extents_t e;cairo_text_extents(g,t,&e);return e.x_advance;}
static void tx(const char*t,double x,double y,double z,double*c){double w=tw(t,z);cairo_move_to(g,x-w/2,y);cairo_set_source_rgb(g,c[0],c[1],c[2]);cairo_show_text(g,t);cairo_new_path(g);}
static void rr(double x,double y,double w,double h,double r){cairo_new_sub_path(g);cairo_arc(g,x+w-r,y+r,r,-M_PI/2,0);cairo_arc(g,x+w-r,y+h-r,r,0,M_PI/2);cairo_arc(g,x+r,y+h-r,r,M_PI/2,M_PI);cairo_arc(g,x+r,y+r,r,M_PI,1.5*M_PI);cairo_close_path(g);}
static void fs(double r,double gg,double b,double w){c3(r,gg,b);cairo_fill_preserve(g);cairo_set_source_rgb(g,IN[0],IN[1],IN[2]);cairo_set_line_width(g,w);cairo_stroke(g);}
static void ln(double x,double y,double X,double Y,double w,double r,double gg,double b){cairo_new_path(g);cairo_move_to(g,x,y);cairo_line_to(g,X,Y);cairo_set_line_width(g,w);c3(r,gg,b);cairo_stroke(g);}
static void ci(double x,double y,double r){cairo_new_path(g);cairo_arc(g,x,y,r,0,2*M_PI);}
static double WH[3]={1,1,1},YE[3]={1,.82,.25};
static void base(int n,double*a,double gx,double gy){s=cairo_image_surface_create(CAIRO_FORMAT_RGB24,W,H);g=cairo_create(s);cairo_set_line_cap(g,1);cairo_set_line_join(g,1);cairo_pattern_t*p=cairo_pattern_create_radial(gx,gy,40,gx,gy,1250);cairo_pattern_add_color_stop_rgb(p,0,.50,.14,.26);cairo_pattern_add_color_stop_rgb(p,.55,.26,.06,.17);cairo_pattern_add_color_stop_rgb(p,1,.07,.02,.08);cairo_set_source(g,p);cairo_paint(g);
 double w=tw("nutz",56);cairo_move_to(g,60,130);c3(.92,.9,.97);cairo_show_text(g,"nutz");cairo_move_to(g,60+w,130);c3(1,.82,.25);cairo_show_text(g,"?");
 char z[40];sprintf(z,"TERS KÖŞE  #%d",n);double q=tw(z,46);cairo_new_path(g);rr(540-q/2-34,192,q+68,82,28);c3(a[0],a[1],a[2]);cairo_fill(g);tx(z,540,250,46,IN);}
static void two(const char*A,const char*B,const char*C2,double y,double z,double*a){tx(A,540,y,z,WH);double w1=tw(B,z),w2=tw(C2,z),x=540-(w1+w2)/2;cairo_move_to(g,x,y+z*1.18);c3(a[0],a[1],a[2]);cairo_show_text(g,B);cairo_move_to(g,x+w1,y+z*1.18);c3(1,1,1);cairo_show_text(g,C2);cairo_new_path(g);}
static void bot(const char*wr,const char*st,double*a,double ang){double w=tw(wr,66);double pk[3]={.93,.86,.9};tx(wr,500,1560,66,pk);ln(500-w/2-14,1540,500+w/2+14,1536,8,.95,.25,.33);ci(500+w/2+72,1538,38);c3(.93,.2,.28);cairo_fill(g);double x=500+w/2+72;ln(x-14,1524,x+14,1552,9,1,1,1);ln(x+14,1524,x-14,1552,9,1,1,1);
 cairo_save(g);cairo_translate(g,540,1690);cairo_rotate(g,ang);double q=tw(st,54);rr(-q/2-30,-54,q+60,98,18);cairo_set_line_width(g,7);c3(a[0],a[1],a[2]);cairo_stroke(g);tx(st,0,14,54,a);cairo_restore(g);}
static void sv(int n){char z[60];sprintf(z,"out/ters_kose_%d_kapak.png",n);cairo_surface_write_to_png(s,z);cairo_destroy(g);cairo_surface_destroy(s);}
static void pizza(double x,double y,double r){ci(x,y,r);fs(.86,.55,.25,10);ci(x,y,r*.86);c3(1,.80,.34);cairo_fill(g);for(int i=0;i<4;i++)ln(x-r*.86*cos(i*M_PI/4),y-r*.86*sin(i*M_PI/4),x+r*.86*cos(i*M_PI/4),y+r*.86*sin(i*M_PI/4),r*.02,.80,.52,.2);for(int i=0;i<8;i++){double a=i*M_PI/4+M_PI/8,q=r*(i%2?.40:.62);ci(x+q*cos(a),y+q*sin(a),r*.125);c3(.84,.2,.18);cairo_fill(g);ci(x+q*cos(a)-r*.03,y+q*sin(a)-r*.03,r*.035);c3(.95,.42,.36);cairo_fill(g);}}
static void coin(double x,double y,double r,const char*t,double sx){cairo_save(g);cairo_translate(g,x,y);cairo_scale(g,sx,1);ci(0,0,r);fs(.98,.74,.2,r*.07);ci(0,0,r*.8);cairo_set_line_width(g,r*.05);c3(.78,.52,.08);cairo_stroke(g);double b[3]={.42,.24,.03};tx(t,0,r*.17,r*(strlen(t)>1?.46:1.1),b);cairo_restore(g);}
int main(){
 {double a[3]={1,.62,.35};base(11,a,540,900);two("Hangisi","daha çok"," pizza?",420,112,a);pizza(300,1010,225);double b[3]={1,1,1};tx("40 cm",300,1320,54,b);pizza(715,880,112);pizza(925,1010,112);pizza(715,1140,112);tx("3 × 20 cm",800,1320,54,b);bot("3 pizza?","İLK CEVABIN YANLIŞ!",a,-.05);sv(11);}
 {double a[3]={.55,.85,1};base(12,a,540,1000);cairo_save(g);cairo_translate(g,540,800);cairo_scale(g,.84,1);ci(0,0,380);fs(.90,.66,.28,14);ci(0,0,335);fs(.62,.80,.90,8);cairo_pattern_t*p=cairo_pattern_create_linear(-300,-300,300,300);cairo_pattern_add_color_stop_rgba(p,0,1,1,1,.55);cairo_pattern_add_color_stop_rgba(p,.45,1,1,1,.05);cairo_pattern_add_color_stop_rgba(p,.55,1,1,1,.3);cairo_pattern_add_color_stop_rgba(p,1,1,1,1,0);ci(0,0,330);cairo_set_source(g,p);cairo_fill(g);cairo_restore(g);
  ci(540,800,205);fs(1,.97,.92,16);for(int i=0;i<12;i++){double t=i*M_PI/6;ln(540+170*sin(t),800-170*cos(t),540+188*sin(t),800-188*cos(t),i%3?6:13,.12,.05,.13);}ln(540,800,540,660,14,.12,.05,.13);ln(540,800,642,800,20,.93,.25,.33);ci(540,800,17);c3(.12,.05,.13);cairo_fill(g);
  two("Aynada 3:00.","Gerçekte"," kaç?",1310,96,a);bot("Saat 3?","TUZAK SORU",a,.05);sv(12);}
 {double a[3]={.70,.95,.45};base(13,a,300,700);two("%20 zam,","%20 indirim","",420,118,a);tx("Fiyat kaç?",540,700,100,WH);
  cairo_save(g);cairo_translate(g,540,1080);cairo_rotate(g,-.10);cairo_new_path(g);cairo_move_to(g,-330,0);cairo_line_to(g,-210,-170);cairo_line_to(g,320,-170);cairo_line_to(g,320,170);cairo_line_to(g,-210,170);cairo_close_path(g);fs(1,.84,.36,14);ci(-228,0,30);fs(.26,.06,.17,10);tx("100 TL",65,52,150,IN);cairo_restore(g);
  for(int k=0;k<2;k++){double x=k?900:190,d=k?1:-1,y=1330;cairo_new_path(g);cairo_move_to(g,x,y+d*80);cairo_line_to(g,x+66,y+d*4);cairo_line_to(g,x+26,y+d*4);cairo_line_to(g,x+26,y-d*76);cairo_line_to(g,x-26,y-d*76);cairo_line_to(g,x-26,y+d*4);cairo_line_to(g,x-66,y+d*4);cairo_close_path(g);if(k)fs(.35,.85,.5,8);else fs(.95,.3,.36,8);}
  bot("100 TL?","%100 EMİN MİSİN?",a,.05);sv(13);}
 {double a[3]={1,.62,.80};base(14,a,760,900);for(int i=2;i>=0;i--){double x=330+i*34,y=520+i*-30;cairo_new_path(g);rr(x,y,400,520,18);fs(.98-.07*i,.97-.07*i,1-.05*i,10);}cairo_set_line_width(g,5);ci(530,780,46);fs(.26,.06,.17,10);
  cairo_new_path(g);cairo_arc(g,820,690,120,-1.9,1.3);cairo_set_line_width(g,16);c3(1,.82,.25);cairo_stroke(g);cairo_new_path(g);cairo_move_to(g,812,830);cairo_line_to(g,872,768);cairo_line_to(g,890,842);cairo_close_path(g);c3(1,.82,.25);cairo_fill(g);tx("3 ×",950,560,90,YE);
  two("3 kez katla, del.","Kaç delik"," var?",1230,100,a);bot("3 delik?","İLK CEVABIN YANLIŞ!",a,-.05);sv(14);}
 {double a[3]={.45,.90,.95};base(15,a,540,1000);two("Buz eriyince","su taşar"," mı?",420,118,a);cairo_new_path(g);cairo_move_to(g,300,800);cairo_line_to(g,360,1370);cairo_line_to(g,720,1370);cairo_line_to(g,780,800);cairo_close_path(g);cairo_pattern_t*p=cairo_pattern_create_linear(0,800,0,1370);cairo_pattern_add_color_stop_rgb(p,0,.42,.80,.98);cairo_pattern_add_color_stop_rgb(p,1,.13,.45,.85);cairo_set_source(g,p);cairo_fill(g);
  cairo_save(g);cairo_translate(g,560,812);cairo_rotate(g,.16);rr(-125,-55,250,235,34);cairo_set_source_rgba(g,.88,.97,1,.94);cairo_fill_preserve(g);cairo_set_line_width(g,10);c3(.12,.05,.13);cairo_stroke(g);ln(-80,-10,-30,-10,14,1,1,1);ln(-80,-10,-80,60,14,1,1,1);cairo_restore(g);
  cairo_new_path(g);cairo_move_to(g,286,740);cairo_line_to(g,356,1390);cairo_line_to(g,724,1390);cairo_line_to(g,794,740);cairo_set_line_width(g,18);c3(.93,.96,1);cairo_stroke(g);ln(300,800,440,800,8,.9,.98,1);ln(690,800,780,800,8,.9,.98,1);
  bot("Taşar?","TUZAK SORU",a,.05);sv(15);}
 {double a[3]={1,.82,.30};base(16,a,540,800);coin(540,640,235,"?",.86);for(int k=-1;k<2;k+=2)for(int i=0;i<3;i++){cairo_new_path(g);cairo_arc(g,540,640,280+i*36,k>0?-.45:M_PI-.45,k>0?.45:M_PI+.45);cairo_set_line_width(g,9);cairo_set_source_rgba(g,1,.86,.5,.6-.16*i);cairo_stroke(g);}for(int i=0;i<5;i++)coin(172+i*184,1050,82,"YAZI",1);
  two("5 kez YAZI geldi.","Sıra turada"," mı?",1270,96,a);bot("Artık tura?","%100 EMİN MİSİN?",a,-.05);sv(16);}
 return 0;}
