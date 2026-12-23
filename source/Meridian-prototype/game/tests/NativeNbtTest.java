// These are SRG runtime member names from actual Minecraft 1.20.1, not test stubs.
import net.minecraft.nbt.CompoundTag;
import com.google.gson.JsonParser;
import java.nio.file.Files;
import java.nio.file.Path;
import net.minecraft.nbt.TagParser;
public class NativeNbtTest{
 public static void main(String[] args)throws Exception{
  var original=TagParser.m_129359_("{GunId:'kordon_precision:polaris',GunFireMode:'SEMI',GunCurrentAmmoCount:4,HasBulletInBarrel:1b,CustomName:'friend',AttachmentSCOPE:{id:'tacz:attachment',Count:1b,tag:{AttachmentId:'kordon_precision:sever24',ZoomNumber:4,Extra:'preserve'}},AttachmentMUZZLE:{id:'tacz:attachment',Count:1b,tag:{AttachmentId:'other:untouched'}}}");
  var start=original.m_6426_();int tests=0;
  for(String arg:args){
   String body=Files.readString(Path.of(arg));
   var parsed=JsonParser.parseString(body).getAsJsonObject();
   if(!parsed.get("function").getAsString().equals("minecraft:set_nbt"))throw new AssertionError("operator");
   original.m_128391_(TagParser.m_129359_(parsed.get("tag").getAsString()));
   var expected=TagParser.m_129359_(parsed.get("tag").getAsString());var probe=original.m_6426_();probe.m_128391_(expected);if(!probe.equals(original))throw new AssertionError("apply");
   var scope=original.m_128469_("AttachmentSCOPE").m_128469_("tag");
   if(scope.m_128451_("ZoomNumber")!=4 || !scope.m_128461_("Extra").equals("preserve")|| !start.m_128469_("AttachmentMUZZLE").equals(original.m_128469_("AttachmentMUZZLE")) || original.m_128451_("GunCurrentAmmoCount")!=4||!original.m_128471_("HasBulletInBarrel")||!original.m_128461_("CustomName").equals("friend"))throw new AssertionError("destructive merge");
   System.out.println("PASS native 1.20.1 NBT preserved zoom, count, chamber, other attachment, custom fields: "+Path.of(arg).getFileName());tests++;
  }if(tests!=6)throw new AssertionError("expected six modifiers");
 }
}
