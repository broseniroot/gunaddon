package dev.kordon.p047.mix;
import dev.kordon.p047.GameAudio047;import com.tacz.guns.client.sound.SoundPlayManager;import com.tacz.guns.client.sound.GunSoundInstance;import net.minecraft.world.entity.Entity;import net.minecraft.resources.ResourceLocation;import org.spongepowered.asm.mixin.Mixin;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(value=SoundPlayManager.class,remap=false)
public abstract class AnimationVolume{
 @Inject(method="playAnimationSound",at=@At("HEAD"),cancellable=true,remap=false)
 private static void k47OwnTimeline(Entity actor,ResourceLocation name,float volume,float pitch,int distance,CallbackInfoReturnable<GunSoundInstance> ci){if(name!=null&&"kordon_precision".equals(name.m_135827_())&&name.m_135815_().startsWith("polaris/"))ci.setReturnValue(GameAudio047.mechanism(actor,name,volume,pitch,distance));}
}
