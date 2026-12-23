package dev.kordon.p047.mix;
import dev.kordon.p047.Client047;import com.tacz.guns.api.client.event.BeforeRenderHandEvent;import com.tacz.guns.api.item.IGun;import com.tacz.guns.client.model.BedrockGunModel;import com.tacz.guns.client.renderer.item.GunItemRendererWrapper;import com.tacz.guns.util.math.MathUtil;import net.minecraft.client.player.LocalPlayer;import net.minecraft.world.item.ItemStack;import org.joml.Quaternionf;import org.spongepowered.asm.mixin.Mixin;import org.spongepowered.asm.mixin.injection.*;
@Mixin(value=GunItemRendererWrapper.class,remap=false)
public abstract class NativeHandCamera{
 @Redirect(method="lambda$applyItemInHandCameraAnimation$3(Lcom/tacz/guns/api/client/event/BeforeRenderHandEvent;Lnet/minecraft/client/player/LocalPlayer;Lcom/tacz/guns/api/item/IGun;Lnet/minecraft/world/item/ItemStack;Lcom/tacz/guns/client/model/BedrockGunModel;)V",at=@At(value="INVOKE",target="Lcom/tacz/guns/util/math/MathUtil;multiplyQuaternion(Lorg/joml/Quaternionf;F)Lorg/joml/Quaternionf;"),remap=false)
 private static Quaternionf k47Hand(Quaternionf rotation,float gain,BeforeRenderHandEvent e,LocalPlayer p,IGun gun,ItemStack item,BedrockGunModel model){return MathUtil.multiplyQuaternion(rotation,Client047.cameraGain(item,gain));}
}
