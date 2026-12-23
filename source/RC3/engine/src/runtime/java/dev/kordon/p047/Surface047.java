package dev.kordon.p047;
/** Sound material categories, only for Minecraft foley. No relation to gameplay harm or any world physics. */
public final class Surface047{
 public static final int SOFT=0,WOOD=1,STONE=2,METAL=3,GLASS=4;
 static final String[] impact={"impact_soft","impact_wood","impact_stone","impact_metal","impact_glass"};
 static final String[] casing={"casing_landing_on_soft_ground","casing_landing_on_wood","casing_landing_on_stone","casing_landing_on_metal","casing_landing_on_stone"};
 public static int of(String id){if(id==null)return SOFT;if(id.contains("glass")||id.contains("ice"))return GLASS;
 if(id.contains("metal")||id.contains("copper")||id.contains("iron")||id.contains("anvil")||id.contains("chain")||id.contains("gold_block")||id.contains("rail")||id.contains("steel"))return METAL;
 if(id.contains("planks")||id.contains("wood")||id.contains("_log")||id.contains("stem")||id.contains("bamboo")||id.contains("chest")||id.contains("barrel")||id.contains("leaves")==false&&(id.contains("oak_")||id.contains("spruce_")||id.contains("birch_")||id.contains("mangrove_")))return WOOD;
 if(id.contains("brick")||id.contains("stone")||id.contains("deepslate")||id.contains("andesite")||id.contains("granite")||id.contains("diorite")||id.contains("basalt")||id.contains("concrete")||id.contains("terracotta")||id.contains("ore"))return STONE;return SOFT;}
 public static boolean valid(int kind){return kind>=0&&kind<impact.length;}
 private Surface047(){}
}
