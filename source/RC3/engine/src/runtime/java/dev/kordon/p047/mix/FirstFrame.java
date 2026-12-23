package dev.kordon.p047.mix;
import dev.kordon.p047.Client047;import com.tacz.guns.client.renderer.item.GunItemRendererWrapper;import com.mojang.blaze3d.vertex.PoseStack;import net.minecraft.client.player.LocalPlayer;import net.minecraft.client.renderer.MultiBufferSource;import net.minecraft.world.item.ItemDisplayContext;import net.minecraft.world.item.ItemStack;import org.spongepowered.asm.mixin.Mixin;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Only consumes our already-authorized *visual* cues. Native first-person initialization stays with TaCZ. */
@Mixin(value=GunItemRendererWrapper.class,remap=false)
public abstract class FirstFrame {
 @Inject(method="renderFirstPerson(Lnet/minecraft/client/player/LocalPlayer;Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/world/item/ItemDisplayContext;Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;IF)V",at=@At("HEAD"),remap=false)
 private void k47Frame(LocalPlayer p,ItemStack s,ItemDisplayContext view,PoseStack ps,MultiBufferSource source,int light,float delta,CallbackInfo ci){Client047.flushPresentation(p,s);}
}
