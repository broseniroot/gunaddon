import java.nio.file.*;import java.util.*;import java.lang.reflect.*;import java.io.*;
import com.google.gson.*;import org.joml.Vector3f;
import com.tacz.guns.client.resource.pojo.model.*;import com.tacz.guns.client.model.*;import com.tacz.guns.client.model.bedrock.*;import com.tacz.guns.client.resource.serialize.*;
import com.tacz.guns.api.client.animation.*;import com.tacz.guns.client.resource.pojo.animation.bedrock.*;
import net.minecraft.resources.ResourceLocation;import com.mojang.blaze3d.vertex.*;import com.mojang.math.Axis;import net.minecraft.client.model.PlayerModel;import net.minecraft.client.model.geom.ModelPart;import net.minecraft.client.model.geom.builders.*;
/** CPU-only capture of actual Forge-client/TaCZ Bedrock transforms/vertices, including the actual vanilla standard and slim sleeve meshes. */
public class NativePose047 {
 static final Gson G=new GsonBuilder().registerTypeAdapter(ResourceLocation.class,new ResourceLocation.Serializer()).registerTypeAdapter(CubesItem.class,new CubesItem.Deserializer()).registerTypeAdapter(Vector3f.class,new Vector3fSerializer()).registerTypeAdapter(AnimationKeyframes.class,new AnimationKeyframesSerializer()).registerTypeAdapter(SoundEffectKeyframes.class,new SoundEffectKeyframesSerializer()).registerTypeAdapter(ParticleEffectKeyframes.class,new ParticleEffectKeyframesSerializer()).create();
 static VertexConsumer vertices(List<float[]> dst){return (VertexConsumer)Proxy.newProxyInstance(NativePose047.class.getClassLoader(),new Class[]{VertexConsumer.class},(p,m,a)->{if(m.getName().equals("m_5954_"))dst.add(new float[]{16*((Number)a[0]).floatValue(),24-16*((Number)a[1]).floatValue(),16*((Number)a[2]).floatValue()});return m.getReturnType()==VertexConsumer.class?p:null;});}
 static PoseStack node(BedrockGunModel g,String name){var s=new PoseStack();var names=new ArrayList<String>();String n=name;while(n!=null){names.add(n);n=g.getBone(n).getParent();}Collections.reverse(names);for(var k:names)g.getNode(k).translateAndRotateAndScale(s);return s;}
 static float[] anchor(BedrockGunModel g,String n,float[] artPoint){var p=g.getBone(n).getPivot();var v=new Vector3f((artPoint[0]-p.get(0))/16,(p.get(1)-artPoint[1])/16,(artPoint[2]-p.get(2))/16);node(g,n).m_85850_().m_252922_().transformPosition(v);return new float[]{16*v.x,24-16*v.y,16*v.z};}
 public static void main(String[] a)throws Exception{
 net.minecraft.SharedConstants.m_142977_();net.minecraft.server.Bootstrap.m_135870_();Path A=Path.of(a[0]);
 var file=G.fromJson(Files.readString(A.resolve("animations/polaris.animation.json")),BedrockAnimationFile.class);
 var rows=new ArrayList<Object>();List<?>[] hands={new ArrayList<>(),new ArrayList<>()};
 ModelPart[][][] arm=new ModelPart[2][2][2];for(int s=0;s<2;s++){var root=LayerDefinition.m_171565_(PlayerModel.m_170825_(new CubeDeformation(0f),s==1),64,64).m_171564_();arm[s][0]=new ModelPart[]{root.m_171324_("right_arm"),root.m_171324_("right_sleeve")};arm[s][1]=new ModelPart[]{root.m_171324_("left_arm"),root.m_171324_("left_sleeve")};}
 var geom=G.fromJson(Files.readString(A.resolve("geo_models/gun/polaris_geo.json")),BedrockModelPOJO.class);var model=new BedrockGunModel(geom,BedrockVersion.NEW);
 var clips=new HashMap<String,ObjectAnimation>();for(var q:Animations.createAnimationFromBedrock(file)){q.applyAnimationListeners(model);clips.put(q.name,q);}
 // Confirm the recorded thermal tail is present exactly once after native TaCZ deserialization and never on the looping visual clip.
 int tailCount=0;for(var entry:clips.entrySet()){var c=entry.getValue().getSoundChannel();if(c==null)continue;var ch=c.content;for(int i=0;i<ch.keyframeSoundName.length;i++){if("kordon_precision:polaris/cooling_loop".equals(ch.keyframeSoundName[i].toString())){if(!entry.getKey().equals("cooling_start")||Math.abs(ch.keyframeTimeS[i]-0.32)>0.000001)throw new AssertionError("thermal tail scheduled at wrong time/owner");tailCount++;}}}
 if(tailCount!=1||clips.get("cooling_loop").getSoundChannel()!=null)throw new AssertionError("thermal tail overlap or missing");System.out.println("PASS real TaCZ native sound channels: cooling_start t=0.320 exactly once; cooling_loop carries no sound channel");
 var requests=JsonParser.parseString(Files.readString(Path.of(a[1]))).getAsJsonArray();
 for(JsonElement r:requests){var e=r.getAsJsonObject();String n=e.get("clip").getAsString();float t=e.get("t").getAsFloat();model.cleanAnimationTransform();clips.get("static_idle").update(false,0);clips.get(n).update(false,t*1e9f);var row=new LinkedHashMap<String,Object>();row.put("clip",n);row.put("time",t);
 for(var entry:e.getAsJsonObject("points").entrySet()){var v=entry.getValue().getAsJsonArray();float[] tar={v.get(1).getAsFloat(),v.get(2).getAsFloat(),v.get(3).getAsFloat()};row.put(entry.getKey(),anchor(model,v.get(0).getAsString(),tar));}
 if(e.has("mesh")){var all=new LinkedHashMap<String,Object>();for(int sl=0;sl<2;sl++)for(int side=0;side<2;side++){
   String armname=side==0?"right":"left";PoseStack ps=node(model,armname+"hand_pos");ps.m_252781_(Axis.f_252403_.m_252977_(180f));var dst=new ArrayList<float[]>();VertexConsumer vc=vertices(dst);for(var seg:arm[sl][side])seg.m_104306_(ps,vc,0,0,1,1,1,1);
   var uniq=new LinkedHashMap<String,float[]>();for(var q:dst)uniq.put(Arrays.toString(q),q);if(uniq.size()<8)throw new IllegalStateException("Native vanilla skin capture failed "+dst.size()+"/"+uniq.size());all.put((sl==0?"classic_":"slim_")+armname,uniq.values());}row.put("native_skins",all);}
 rows.add(row);}
 var staticCubes=new TreeMap<String,Object>();
 for(var bn:new String[]{"stock","bipod_left","grip","forearm","bolt_handle"}){model.cleanAnimationTransform();var ds=new ArrayList<Object>();var node=model.getNode(bn);for(var cube:node.cubes){var vv=new ArrayList<float[]>();cube.compile(node(model,bn).m_85850_(),vertices(vv),0,0,1,1,1,1);ds.add(vv);}staticCubes.put(bn,ds);}
 Files.writeString(Path.of(a[2]), G.toJson(Map.of("samples",rows,"static_cube_vertices",staticCubes)));System.out.println("native sampled "+rows.size()+" rig instants, "+clips.size()+" actual TaCZ action records, real vanilla Steve/Alex sleeve vertices");}
}
