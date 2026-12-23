// Instantiate TaCZ's real client-side Bedrock model classes and query their resolved functional paths.
// Intentionally performs no GL rendering, fake screenshots, or modifications to Minecraft or game assets.
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.tacz.guns.client.model.BedrockGunModel;
import com.tacz.guns.client.model.FunctionalBedrockPart;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import com.tacz.guns.client.model.functional.LeftHandRender;
import com.tacz.guns.client.model.functional.RightHandRender;
import com.tacz.guns.client.model.BedrockAttachmentModel;
import com.tacz.guns.client.resource.pojo.model.BedrockVersion;
import com.tacz.guns.client.resource.pojo.model.BedrockModelPOJO;
import com.tacz.guns.client.resource.pojo.model.CubesItem;
import com.tacz.guns.client.resource.serialize.Vector3fSerializer;
import net.minecraft.resources.ResourceLocation;
import org.joml.Vector3f;
import java.nio.file.Path;
import java.nio.file.Files;
import java.util.List;
public class NativeRigProbe {
 static void req(boolean v,String what){if(!v)throw new IllegalStateException(what);System.out.println("PASS native resolved "+what);}
 static void verifyHand(BedrockGunModel gun,String name,String side){
   BedrockPart animated=gun.getNode(side+"hand");
   BedrockPart locator=gun.getNode(side+"hand_pos");
   req(animated!=null && locator!=null && animated.children.contains(locator),name+" "+side+" hand locator attached to animated bone");
   FunctionalBedrockPart part=(FunctionalBedrockPart)locator;Object renderer=part.functionalRenderer.apply(part);
   if(side.equals("left"))req(renderer instanceof LeftHandRender,name+" native left player-skin renderer");
   else req(renderer instanceof RightHandRender,name+" native right player-skin renderer");
 }
 public static void main(String[] args)throws Exception{
  net.minecraft.SharedConstants.m_142977_();
  net.minecraft.server.Bootstrap.m_135870_();
  Gson gson=new GsonBuilder().registerTypeAdapter(ResourceLocation.class,new ResourceLocation.Serializer()).registerTypeAdapter(CubesItem.class,new CubesItem.Deserializer()).registerTypeAdapter(Vector3f.class,new Vector3fSerializer()).create();
  Path root=Path.of(args[0]);String[] gn={"gun/polaris_geo","gun/lod/polaris","gun/polaris_echo_geo","gun/lod/polaris_echo","gun/polaris_eclipse_geo","gun/lod/polaris_eclipse","gun/polaris_supported_geo","gun/lod/polaris_supported","gun/polaris_echo_supported_geo","gun/lod/polaris_echo_supported","gun/polaris_eclipse_supported_geo","gun/lod/polaris_eclipse_supported"},sn={"attachment/horizon24_geo","attachment/lod/horizon24","attachment/horizon24_echo_geo","attachment/lod/horizon24_echo","attachment/horizon24_eclipse_geo","attachment/lod/horizon24_eclipse"};
  for(String name:gn){
   var doc=gson.fromJson(Files.readString(root.resolve("geo_models/"+name+".json")),BedrockModelPOJO.class);
   var gun=new BedrockGunModel(doc,BedrockVersion.NEW);
   req(gun.getRootNode()!=null,name+" root");
   for(var paths:List.of(gun.getIronSightPath(),gun.getIdleSightPath(),gun.getThirdPersonHandOriginPath(),gun.getFixedOriginPath(),gun.getGroundOriginPath(),gun.getMuzzleFlashPosPath(),gun.getScopePosPath()))req(paths!=null && !paths.isEmpty(),name+" "+paths.get(paths.size()-1).name);
   for(String h:new String[]{"righthand","righthand_pos","lefthand","lefthand_pos","constraint","camera"})req(gun.getIndexBones().containsKey(h),name+" "+h);
   req(gun.getRenderHand(),name+" native hand drawing enabled");
   verifyHand(gun,name,"left");verifyHand(gun,name,"right");
   for(String anchor:new String[]{"screen_top_pos","screen_mid_pos","screen_low_pos"})req(gun.getNode(anchor)!=null, name+" live display anchor "+anchor);
  }
  for(String name:sn){
   var doc=gson.fromJson(Files.readString(root.resolve("geo_models/"+name+".json")),BedrockModelPOJO.class);
   var sc=new BedrockAttachmentModel(doc,BedrockVersion.NEW);sc.setIsScope(true);
   for(String b:new String[]{"division","ocular_scope","scope_view","rangefinder_text_show_pos"})req(sc.getIndexBones().containsKey(b),name+" "+b);
   var path=sc.getScopeViewPath(1);req(path!=null && !path.isEmpty(),name+" rendered view number 1");
  }
 }
}
