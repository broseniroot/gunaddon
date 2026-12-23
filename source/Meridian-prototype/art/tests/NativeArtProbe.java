import java.nio.file.*;
import java.util.*;
import com.google.gson.*;
import com.tacz.guns.client.resource.pojo.model.*;
import com.tacz.guns.client.resource.pojo.animation.bedrock.*;
import com.tacz.guns.client.resource.serialize.*;
import net.minecraft.resources.ResourceLocation;
import org.joml.Vector3f;

public class NativeArtProbe {
 public static void main(String[] args) throws Exception {
  Gson gson = new GsonBuilder().registerTypeAdapter(ResourceLocation.class,new ResourceLocation.Serializer())
   .registerTypeAdapter(CubesItem.class,new CubesItem.Deserializer()).registerTypeAdapter(Vector3f.class,new Vector3fSerializer())
   .registerTypeAdapter(AnimationKeyframes.class,new AnimationKeyframesSerializer()).registerTypeAdapter(SoundEffectKeyframes.class,new SoundEffectKeyframesSerializer())
   .registerTypeAdapter(ParticleEffectKeyframes.class,new ParticleEffectKeyframesSerializer()).create();
  Path base=Path.of(args[0]);for(String name:List.of("gun/polaris_geo","gun/lod/polaris","attachment/sever24_geo","attachment/lod/sever24")){
    var geo=gson.fromJson(Files.readString(base.resolve("geo_models/"+name+".json")),BedrockModelPOJO.class);
    var model=geo.getGeometryModelNew();int cubes=0;for(BonesItem bone:model.getBones()){
     if(bone.getCubes()==null)continue; for(CubesItem c:bone.getCubes()){if(c.getFaceUv()==null||c.getOrigin()==null||c.getSize()==null)throw new Exception("Missing native geometry: "+name);cubes++;}}
    System.out.printf("PASS native TaCZ geometry %s, Bedrock %s, %d bones, %d cubes%n",name,geo.getFormatVersion(),model.getBones().size(),cubes);
  }
  var f=gson.fromJson(Files.readString(base.resolve("animations/polaris.animation.json")),BedrockAnimationFile.class);
  int keys=0,channels=0,soundEvents=0;
  for(var entry:f.getAnimations().entrySet()){
   var a=entry.getValue();
   for(var b:a.getBones().values()) for(var ch:Arrays.asList(b.getPosition(),b.getRotation(),b.getScale()))if(ch!=null){channels++;keys+=ch.getKeyframes().size();}
   if(a.getSoundEffects()!=null)for(var id:a.getSoundEffects().getKeyframes().values()){if(!Files.isRegularFile(base.resolve("tacz_sounds/"+id.m_135815_()+".ogg")))throw new Exception("Missing resource for "+id);soundEvents++;}
  }
  if(f.getAnimations().size()<20 || keys<400||soundEvents<12)throw new Exception("Incomplete animation parse");
  System.out.printf("PASS native TaCZ animation parser %d clips, %d channels, %d keyframes, %d sound events%n",f.getAnimations().size(),channels,keys,soundEvents);
  System.out.printf("JVM: %s; native serializers only; not a running game client.%n",System.getProperty("java.version"));
 }
}
