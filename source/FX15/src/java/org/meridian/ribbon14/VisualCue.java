package org.meridian.ribbon14;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Listen to an existing, already-validated client presentation cue. No network or gameplay callback. */
@Mixin(targets="dev.kordon.p047.GameAudio047",remap=false)
abstract class VisualCue {
 @Inject(method="playShotExtras(Lnet/minecraft/world/entity/Entity;IJ)V",at=@At("HEAD"),require=1,remap=false)
 private static void ribbon14$show(Entity actor,int mode,long cueStamp,CallbackInfo ci){if(mode==2) Ribbon.show(actor,cueStamp);}
}
