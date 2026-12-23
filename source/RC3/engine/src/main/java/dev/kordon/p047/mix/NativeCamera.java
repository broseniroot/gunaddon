package dev.kordon.p047.mix;
import dev.kordon.p047.Client047;import com.tacz.guns.client.renderer.item.AnimateGeoItemRenderer;import net.minecraft.world.item.ItemStack;import net.minecraftforge.client.event.ViewportEvent;import org.spongepowered.asm.mixin.Mixin;import org.spongepowered.asm.mixin.injection.*;
/** Scale the authored native camera pose instead of stacking an additional 20Hz camera kick on it. */
@Mixin(value=AnimateGeoItemRenderer.class,remap=false)
public abstract class NativeCamera{
 @ModifyVariable(method="applyLevelCameraAnimation(Lnet/minecraftforge/client/event/ViewportEvent$ComputeCameraAngles;Lnet/minecraft/world/item/ItemStack;F)V",at=@At("HEAD"),argsOnly=true,ordinal=0,remap=false)
 private float k47Camera(float original,ViewportEvent.ComputeCameraAngles e,ItemStack s,float input){return Client047.cameraGain(s,original);}
}
