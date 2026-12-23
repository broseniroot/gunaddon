package dev.kordon.p047;
import net.minecraftforge.api.distmarker.Dist;import net.minecraftforge.eventbus.api.SubscribeEvent;import net.minecraftforge.fml.common.Mod;import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import com.tacz.guns.client.model.papi.PapiManager;
@Mod.EventBusSubscriber(modid="kordon_precision",value=Dist.CLIENT,bus=Mod.EventBusSubscriber.Bus.MOD)
public final class DisplayHooks{
 @SubscribeEvent public static void setup(FMLClientSetupEvent e){e.enqueueWork(()->{PapiManager.addPapi("k47_top",s->Client047.screen(0,s));PapiManager.addPapi("k47_mid",s->Client047.screen(1,s));PapiManager.addPapi("k47_low",s->Client047.screen(2,s));});}
}
