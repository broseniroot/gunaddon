package dev.kordon.p047.mix;
import dev.kordon.p047.Client047;import com.tacz.guns.client.gameplay.LocalPlayerAim;import com.tacz.guns.resource.pojo.data.gun.GunData;import org.spongepowered.asm.mixin.Mixin;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(value=LocalPlayerAim.class,remap=false)
public abstract class AimInput{
 @Inject(method="getAlphaProgress",at=@At("RETURN"),cancellable=true,remap=false)
 private void k047Duration(GunData d,CallbackInfoReturnable<Float> ci){if(Client047.held())ci.setReturnValue(ci.getReturnValueF()*Client047.aimFactor());}
}
