package dev.kordon.p047.mix;
import dev.kordon.p047.Client047;import dev.kordon.p047.View047;
import net.minecraft.client.renderer.LightTexture;import net.minecraft.world.level.dimension.DimensionType;
import org.spongepowered.asm.mixin.Mixin;import org.spongepowered.asm.mixin.Unique;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.*;
/** Optional visible-light contrast in the existing 16x16 native lightmap only. No terrain, model, framebuffer or entity pass. */
@Mixin(value=LightTexture.class,remap=false)
public abstract class NightContrast{
 @Unique private static float kp047Mix;
 @Inject(method={"m_109881_(F)V","updateLightTexture(F)V"},at=@At("HEAD"),remap=false)
 private void k47Start(float delta,CallbackInfo ci){kp047Mix=Client047.nightLevel();}
 @Inject(method={"m_109881_(F)V","updateLightTexture(F)V"},at=@At("RETURN"),remap=false)
 private void k47End(float delta,CallbackInfo ci){kp047Mix=0;}
 @Inject(method={"m_234316_(Lnet/minecraft/world/level/dimension/DimensionType;I)F","getBrightness(Lnet/minecraft/world/level/dimension/DimensionType;I)F"},at=@At("RETURN"),cancellable=true,remap=false)
 private static void k47LowLight(DimensionType dim,int n,CallbackInfoReturnable<Float> ci){if(kp047Mix>0)ci.setReturnValue(View047.light(ci.getReturnValueF(),kp047Mix));}
}
