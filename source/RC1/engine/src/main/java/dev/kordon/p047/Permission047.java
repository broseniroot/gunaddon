package dev.kordon.p047;
import net.minecraft.server.level.ServerPlayer;import net.minecraft.core.BlockPos;import net.minecraftforge.eventbus.api.Event;import net.minecraftforge.common.MinecraftForge;import net.minecraftforge.fml.ModList;
/** Non-mutating permission query. No break/place events, OP grants or fake protection decisions. */
public final class Permission047{
 @Event.HasResult public static final class Check extends Event{public final ServerPlayer player;public final BlockPos cell;public Check(ServerPlayer p,BlockPos b){player=p;cell=b;}}
 public static boolean allows(ServerPlayer p,BlockPos b){
   var world=p.serverLevel();if(!world.getWorldBorder().isWithinBounds(b)||!world.mayInteract(p,b))return false;
   Check check=new Check(p,b);MinecraftForge.EVENT_BUS.post(check);
   if(check.getResult()==Event.Result.DENY)return false;if(check.getResult()==Event.Result.ALLOW)return true;
   // Without a claim provider only an explicitly reviewed unclaimed test/server world can opt in.
   for(String id:CLAIMS)if(ModList.get().isLoaded(id))return false;
   return Settings.R.allowConfirmedUnclaimed;
 }
 private static final String[] CLAIMS={"ftbchunks","openpartiesandclaims","flan","cadmus","argonauts","minecolonies","chunk_claim","landclaim","griefdefender","serverutilities"};
 private Permission047(){}
}
