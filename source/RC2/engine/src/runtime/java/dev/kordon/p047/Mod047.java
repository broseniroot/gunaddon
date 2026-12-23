package dev.kordon.p047;
import net.minecraftforge.fml.common.Mod;import net.minecraftforge.fml.ModLoadingContext;import net.minecraftforge.fml.config.ModConfig;import net.minecraftforge.fml.event.config.ModConfigEvent;import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;import net.minecraft.resources.ResourceLocation;
@Mod("kordon_precision") public final class Mod047{
 public static final String NS="kordon_precision";
 public static ResourceLocation key(String s){return new ResourceLocation(NS,s);}
 public Mod047(){
  var ctx=ModLoadingContext.get();ctx.registerConfig(ModConfig.Type.SERVER,Settings.SERVER,"kordon-047-server.toml");ctx.registerConfig(ModConfig.Type.CLIENT,Settings.CLIENT,"kordon-047-client.toml");ctx.registerConfig(ModConfig.Type.COMMON,Settings.COMMON,"kordon-047-common.toml");
  var bus=FMLJavaModLoadingContext.get().getModEventBus();bus.addListener(this::config);Net.init();
 }
 private void config(ModConfigEvent e){if(e.getConfig().getSpec()==Settings.COMMON&&!(e instanceof ModConfigEvent.Unloading)&&Settings.debug.get())com.mojang.logging.LogUtils.getLogger().info("[047] Loaded local configuration. No identifiers collected.");if(e.getConfig().getSpec()==Settings.SERVER&& !(e instanceof ModConfigEvent.Unloading))Settings.reload();}
}
