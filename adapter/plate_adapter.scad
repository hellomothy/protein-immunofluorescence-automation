// Two-motor prototype, F686 assembly/printability fixes, 2026-11-13. Units mm.
// Removable tray gears: slide bearings onto tray journals BEFORE attaching gears.
// Motor pinion socket +0.2 mm overall over original: 5.35 mm round envelope, 3.35 mm across flats.
// F686ZZ: 6x13x5, nominal flange 15x1.1. Six required; two 685 motor bearings retained.
include <gear_profiles.scad>
$fn=48; part="assembly"; pitch=0; roll=0; hardware=true; show_trays=true;
PZ=36; CX=63.9; H=22; rise=9.2996975757;
module box(s){cube(s,center=true);}
module ax(d,h){rotate([0,90,0])cylinder(d=d,h=h,center=true);}
module ay(d,h){rotate([90,0,0])cylinder(d=d,h=h,center=true);}
module beam(a,b,s=[6,4,4]){hull(){translate(a)box(s);translate(b)box(s);}}
module rounded(w,d,h){hull()for(x=[2,w-2],y=[2,d-2])translate([x,y,0])cylinder(r=2,h=h);}
module gx(n,phase=0,w=6){multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])linear_extrude(height=w,center=true)rotate(phase)if(n==12)profile_12();else profile_48();}
module gy(n,phase=0,w=6){rotate([90,0,0])linear_extrude(height=w,center=true)rotate(phase)if(n==12)profile_12();else profile_48();}
module cutF686(){
 ax(13.2,5.2);ax(10.5,9);
 translate([1.95,0,0])ax(15.2,1.3); // flange toward +local X, within total bearing width
 translate([0,0,10])box([5.2,13.2,20]);
 translate([1.95,0,10])box([1.3,15.2,20]);
 translate([0,0,10])box([9,10.5,20]);
 translate([0,0,8.3])ay(3.5,25);
}
module outerF686(){translate([0,0,1])box([7,20.5,24]);}
module cut685(){ax(11.1,6);}
module outer685(){union(){ax(13.4,3.8);translate([0,0,-5.5])box([3.8,13.4,6]);}}
module bearingF686(){difference(){union(){ax(13,5);translate([1.95,0,0])ax(15,1.1);}ax(6,6);}}
module bearing(d,w){difference(){ax(d,w);ax(5,w+1);}}
module pinion(){difference(){gx(12);intersection(){ax(5.35,8);box([9,3.35,8]);}}}
module sensor_stand(){difference(){union(){pitch_sensor_mount();translate([49.5,30.1,2])cylinder(d=2.5,h=2.2);translate([56,29,6.5])box([20,10,5]);}for(x=[56.5]){translate([x,30.1,6.5])cylinder(d=3.5,h=7,center=true);translate([x,30.1,6.5])cylinder(d=6.6,h=3,$fn=6);}}}
module pitch_sensor_mount(){difference(){union(){for(x=[-6.35,6.35],z=[-10.16,10.16])translate([CX+x,25,PZ+z])ay(5,2);for(z=[-10.16,10.16]){beam([CX-6.35,25,PZ+z],[CX+6.35,25,PZ+z],[3,2,2]);}beam([64,25,5.5],[64,25,PZ+9],[4,2,3]);}for(x=[-6.35,6.35],z=[-10.16,10.16])translate([CX+x,25,PZ+z])ay(2.4,5);}}
module base(){difference(){union(){rounded(127.8,85.5,4);for(y=[5,81.5]){translate([CX,y,PZ])rotate([0,0,90])outerF686();beam([CX,y,4],[CX,y,PZ-8],[20.5,7,4]);}
 for(x=[70.4,105.4]){translate([x,49,PZ-8])ay(8.5,2);beam([x,49,4],[x,49,PZ-8],[8.5,2,4]);}
 translate([87.9,46.8,PZ])rotate([0,0,90])outer685();beam([87.9,46.8,4],[87.9,46.8,PZ-7],[15,3.8,4]);
 translate([96.9,34.7,PZ])ay(6,3);beam([96.9,34.7,4],[96.9,34.7,PZ],[6,3,3]);
 }translate([49.5,30.1,1.8])cylinder(d=3.4,h=2.3);for(x=[56.5]){translate([x,30.1,2])cylinder(d=3.5,h=6,center=true);translate([x,30.1,-.1])cylinder(d=6.4,h=2.1);}
 translate([96.9,34.7,PZ])ay(2.7,6);for(y=[5,81.5])translate([CX,y,PZ])rotate([0,0,90])cutF686();translate([87.9,46.8,PZ])rotate([0,0,90])cut685();for(x=[70.4,105.4]){translate([x,49,PZ-8])ay(3.5,6);translate([x,48,PZ-8])rotate([-90,0,0])cylinder(d1=6.9,d2=3.5,h=1.7);}}}
module roll_sensor_mount(){difference(){union(){for(y=[-6.35,6.35],z=[-10.16,10.16])translate([94.15,21.375+y,z])ax(5,2);for(y=[-6.35,6.35])beam([94.15,21.375+y,-16],[94.15,21.375+y,10.16],[2,3,3]);beam([94.15,15.025,-16],[109,21.375,-12],[3,4,4]);beam([94.15,27.725,-16],[109,21.375,-12],[3,4,4]);}for(y=[-6.35,6.35],z=[-10.16,10.16])translate([94.15,21.375+y,z])ax(2.4,6);}}
module frame()
{
    difference()
    {
        union()
        {
            for(y=[21.375,65.625])
                for(x=[42.3,109])
                    translate([x,y,0])
                        outerF686();

            beam([42.3,21.375,-12],[89,21.375,-12]);
            beam([89,21.375,-12],[93,21.375,-16]);
            beam([93,21.375,-16],[101,21.375,-16]);
            beam([101,21.375,-16],[109,21.375,-12]);

            beam([42.3,65.625,-11],[63,65.625,-11],[7,6,6]);
            beam([63.15,65.625,-11],[75,65.625,16],[4,6,6]);
            beam([83,65.625,16],[100,65.625,16],[15,6,6]);

            intersection()
            {
                beam([115,65.625,16],[130,65.625,-8],[30,20.5,6]);
                translate([60,65.625,0])
                    box([105,30,60]);
            }

            beam([CX,10.8,-12],[CX,18.5,-12]);
            beam([CX,64.625,-12],[CX,75.5,-12]);
            beam([43.05,25,-12],[43.05,61,-12],[5,5,4]);
            beam([43.05,39,-18],[43.05,32,-13],[5,4,5]);
            beam([43.05,44.5,-18],[43.05,51.5,-13],[5,4,5]);
            beam([122,20,-8.25],[122,63.35,-8.25],[6,5,5.5]);
            beam([110,13.625,-8.25],[122.5,20,-8.25],[5,5,5.5]);
            beam([110,73.375,-8.25],[122.5,67,-8.25],[5,5,5.5]);

            for(y=[9.3,77.2])
            {
                translate([CX,y,0])
                    ay(10,3);

                beam(
                    [CX,y<40?10.8:75.5,0],
                    [CX,y<40?10.8:75.5,-12]
                );
            }

            translate([CX,5.15,0])
                ay(5.75,5.3);

            translate([CX,81.1,0])
                ay(5.75,5.8);

            translate([CX,41.7,0])
                intersection()
                {
                    gy(48);

                    translate([18.625,0,-43.5])
                        box([50,10,113]);
                }

            translate([CX,20,0])
                ay(10,4);

            beam([CX,20,0],[CX,20,-12]);

            for(y=[26,61])
            {
                translate([27.6,y,rise-8])
                    ax(8.5,2);

                beam(
                    [27.6,y,rise-8],
                    [27.6,43.5,-18.5],
                    [2,8.5,4]
                );
            }

            beam([29.5,41.7,-17],[CX-5,41.7,-17],[5,6,7]);

            translate([29.8,43.5,rise])
                outer685();

            beam(
                [29.8,43.5,rise-7],
                [29.8,43.5,-18.5],
                [3.8,15,4]
            );

            roll_sensor_mount();

            translate([43.05,41.7,rise-7.85])
                ax(6,5);

            beam(
                [43.05,41.7,rise-9],
                [43.05,41.7,-19],
                [5,6,3]
            );
        }

        translate([125,65.625,0])
        {
            ax(10.5,25);

            translate([0,0,10])
                box([10,10.5,20]);
        }

        for(y=[8.3,78.2])
            translate([CX,y,0])
                difference()
                {
                    ay(10.2,1.02);
                    ay(7.2,1.2);
                }

        translate([43.05,41.7,rise-9])
            ax(2.7,8);

        for(y=[21.375,65.625])
            for(x=[42.3,109])
                translate([x,y,0])
                    cutF686();

        translate([29.8,43.5,rise])
            cut685();

        translate([28,45,rise])
            ax(9.4,.6);

        for(y=[26,61])
        {
            translate([27.6,y,rise-8])
                ax(3.5,6);

            translate([28.6,y,rise-8])
                rotate([0,-90,0])
                    cylinder(d1=6.9,d2=3.5,h=1.7);
        }

        translate([CX,20.75,0])
            ay(5.2,2.7);
    }
}
// Gear bore and tray key share a double-flat orientation; phase remains part-specific.
module gear_socket(){intersection(){ax(5.95,10);box([11,4.95,8]);}}
module tray_gear(i=0){difference(){union(){
 translate([35,0,0])gx(48,i==0?22.7982480997:198.3026278504);
 translate([38.7,0,0])ax(7.2,1.6); // inner-ring shoulder ends at X39.5
 }
 translate([35.75,0,0])gear_socket();
 // One dot = A, two dots = B, on the outward gear face.
 if(i==0)translate([32.25,0,12])ax(1.2,.7);
 else for(y=[-1.4,1.4])translate([32.25,y,12])ax(1.2,.7);
}}
module tray(i=0){difference(){union(){
 translate([0,-21.375,H])rounded(127.8,42.75,4);
 for(x=[21.3,63.9,106.5])translate([x,0,H+4])difference(){cylinder(d=42.4,h=7.5);translate([0,0,-.1])cylinder(d=40.4,h=7.7);for(s=[-1,1])translate([-6,s>0?16:-24,1.5])cube([12,8,7.5]);}
 // Wider roots preserve the bearing-side clearance faces.
 for(x=[50,117]){translate([x,0,H/2])box([6,14,H]);translate([x,0,0])ax(10,6);}
 // Unobstructed, keyed left end lets an F686 slide onto the shaft.
 translate([41.15,0,0])ax(5.75,17.7); // X32.3..50; flats are cut below
 translate([45.5,0,0])rotate([0,90,0])cylinder(d1=5.75,d2=10,h=2);
 translate([109.5,0,0])ax(5.75,13); // free magnet end remains X103
 translate([113,0,0])ax(7.2,2);
 }
 for(s=[-1,1])translate([35.85,s*6.1875,0])box([7.3,7.625,8]); // flats end precisely at X39.5
 // M3 x20 through-clearance bolt into side-loaded M3 metal nut.
 translate([42.25,0,0])ax(3.5,20.1); // X32.2..52.3, blind end
 translate([49.9,-4,0])box([2.7,8,5.8]);
 translate([49.9,0,0])rotate([0,90,0])rotate([0,0,30])cylinder(d=6.697,h=2.7,center=true,$fn=6);
}}
module pcb_x(){color("#246743")box([1.6,17.78,25.4]);color("#222222")translate([1.675,0,0])box([1.75,4,5]);}
module pcb_y(){rotate([0,0,-90])pcb_x();}
module motor_x(){color("#aaaeb6")translate([-10,0,-8])ax(28,20);color("#aaaeb6")translate([-.8,0,-8])box([1.6,42,7]);color("#888888")translate([.75,0,0])ax(9,1.5);color("#555555")translate([6.5,0,0])ax(5,10);}
module pitch_tf(){translate([CX,0,PZ])rotate([0,pitch,0])translate([-CX,0,0])children();}
module assembly(){color("#b7c3d0")base();color("#b7c3d0")sensor_stand();if(hardware){for(y=[5,81.5])translate([CX,y,PZ])rotate([0,0,90])color("silver")bearingF686();translate([87.9,46.8,PZ])rotate([0,0,90])color("silver")bearing(11,3);translate([87.9,50,PZ])rotate([0,0,-90])motor_x();translate([CX,26.3,PZ])pcb_y();}
 color("#d9903d")translate([87.9,41.7,PZ])rotate([0,0,-90])rotate([15+4*pitch,0,0])pinion();
 pitch_tf(){color("#e1ad61")frame();color("#d9903d")translate([35,43.5,rise])rotate([187.7982480997-4*roll,0,0])pinion();
 if(hardware){for(y=[21.375,65.625])for(x=[42.3,109])translate([x,y,0])color("silver")bearingF686();translate([29.8,43.5,rise])color("silver")bearing(11,3);translate([26.6,43.5,rise])motor_x();translate([95.95,21.375,0])pcb_x();translate([101.75,21.375,0])color("silver")ax(5,2.5);translate([CX,20.75,0])color("silver")ay(5,2.5);}
 for(i=[0,1])translate([0,21.375+44.25*i,0])rotate([roll,0,0]){if(show_trays)color(i==0?"#328da5":"#32778d")tray(i);color(i==0?"#328da5":"#32778d")tray_gear(i);}
}}
if(part=="assembly")assembly();else if(part=="base")base();else if(part=="sensor_stand")sensor_stand();else if(part=="frame")frame();else if(part=="tray_A")tray(0);else if(part=="tray_B")tray(1);else if(part=="pinion")pinion();else if(part=="tray_gear_A")tray_gear(0);else if(part=="tray_gear_B")tray_gear(1);
// Simple stroke labels avoid font dependencies and keep strokes printable.
module glyph(c){
 b=[[0,1.7,1.3,.3],[1,1,.3,.7],[1,.3,.3,.7],[0,0,1.3,.3],[0,.3,.3,.7],[0,1,.3,.7],[0,.85,1.3,.3]];
 nums=[[0,1,2,3,4,5],[1,2],[0,1,6,4,3],[0,1,6,2,3],[5,6,1,2],[0,5,6,2,3],[0,5,6,4,2,3],[0,1,2],[0,1,2,3,4,5,6],[0,1,2,3,5,6]];
 d=ord(c)-48;
 seg=d>=0&&d<=9?nums[d]:c=="F"?[0,5,6,4]:c=="R"?[0,1,5,6,4]:c=="A"?[0,1,2,4,5,6]:c=="G"?[0,5,4,3,2,6]:c=="J"?[1,2,3,4]:c=="T"?[0]:[];
 for(i=seg)translate([b[i][0],b[i][1]])square([b[i][2],b[i][3]]);
 if(c=="R")hull(){translate([.55,.85])square(.3);translate([1,0])square(.3);}
 if(c=="T")translate([.5,0])square([.3,2]);
 if(c=="M"){square([.3,2]);translate([1,0])square([.3,2]);hull(){translate([0,1.7])square(.3);translate([.5,1])square(.3);}hull(){translate([1,1.7])square(.3);translate([.5,1])square(.3);}}
 if(c=="+"){translate([0,.85])square([1.3,.3]);translate([.5,.35])square([.3,1.3]);}
 if(c==".")translate([.4,0])square(.3);
}
module label(s,size=2.6){scale([size/2,size/2])translate([-((len(s)-1)*1.6+1.3)/2,0])for(i=[0:len(s)-1])translate([i*1.6,0])glyph(s[i]);}
// Optional all-bearing coupon. Labels show diametral allowance; units mm.
module coupon_ring(x,y,id,od,w,flange=0){
 for(j=[0:2])let(c=j*.1,xx=x+40*j)translate([xx,y,1.3])difference(){
  cylinder(d=(flange>0?flange:od)+c+4,h=w+.3);
  translate([0,0,-.1])cylinder(d=od+c,h=w+.5);
  if(flange>0)translate([0,0,w+.3-1.3])cylinder(d=flange+c,h=1.4);
 }
}
module fit_coupon(){difference(){union(){
 rounded(124,124,1.4);
 coupon_ring(22,24,12.7,28.575,7.938);
 coupon_ring(22,60,8,22,7);
 coupon_ring(22,87,6,13,5,15);
 coupon_ring(22,111,5,11,3);
 for(j=[0:2])let(xx=22+40*j){
  translate([xx,4,1.4])linear_extrude(.5)label(str("R8 +",j*.1));
  translate([xx,42,1.4])linear_extrude(.5)label(str("608 +",j*.1));
  translate([xx,74,1.4])linear_extrude(.5)label(str("F686 +",j*.1));
  translate([xx,100,1.4])linear_extrude(.5)label(str("685 +",j*.1));
 }
 translate([42,87,1.4])cylinder(d=5.75,h=8);
 translate([82,87,1.4])cylinder(d=5.75,h=8);
 translate([42,111,1.4])cylinder(d=9,h=5);
 translate([82,111,1.4])cylinder(d=10,h=6);
 for(a=[[42,94,"J6"],[82,94,"JT"],[42,118,"MAG"],[82,118,"MTR"]])translate([a[0],a[1],1.4])linear_extrude(.5)label(a[2],size=2.4);
 }
 // Underside ejector openings leave a lip supporting the bearing outer ring.
 for(j=[0:2])for(a=[[24,28.575],[60,22],[87,13],[111,11]])translate([22+40*j,a[0],-.1])cylinder(d=a[1]-2,h=1.6);
 translate([42,111,3.8])cylinder(d=5.2,h=3);
 translate([82,111,1.4])intersection(){cylinder(d=5.35,h=7);translate([-1.675,-4,0])cube([3.35,8,7]);}
}}
if(part=="fit_coupon")fit_coupon();
