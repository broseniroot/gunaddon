package dev.kordon.p047.mix;
import dev.kordon.p047.*;import com.tacz.guns.client.input.InspectKey;
import org.spongepowered.asm.mixin.Mixin;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.*;import net.minecraftforge.event.TickEvent;
@Mixin(value=InspectKey.class,remap=false)
public abstract class InspectInput {
 @Inject(method="onInspectPress",at=@At("HEAD"),cancellable=true,remap=false)
 private static void k047Key(CallbackInfoReturnable<Boolean> ci){if(Client047.action(Machine.Input.INSPECT))ci.setReturnValue(true);}
}
