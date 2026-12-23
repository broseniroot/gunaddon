package dev.kordon.precision;
public class PassSoundTest{
 private static void ok(boolean x,String s){if(!x)throw new AssertionError(s);System.out.println("PASS "+s);}
 public static void main(String[] ignored){ok(PassSound.near(0,40,0,12,40,0,9,41,1),"recorded nearby crossing");
 ok(!PassSound.near(0,40,0,12,40,0,18,40,0),"never predict a future crossing");
 ok(!PassSound.near(1,1,1,1,1,1,1,1,1),"ignore idle object");
 ok(!PassSound.near(0,40,0,12,40,0,9,44,1),"outside hearing effect radius");
 ok(PassSound.near(12,40,0,0,40,0,9,41,1),"recorded crossing, opposite orientation");}
}
