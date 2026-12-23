package dev.kordon.p047.mix;
import dev.kordon.p047.*;import com.tacz.guns.client.input.ReloadKey;
import org.spongepowered.asm.mixin.Mixin;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.*;import net.minecraftforge.event.TickEvent;
@Mixin(value=ReloadKey.class,remap=false)
public abstract class ReloadInput {
 @Inject(method="onReloadPress",at=@At("HEAD"),cancellable=true,remap=false)
 private static void k047Key(CallbackInfoReturnable<Boolean> ci){if(Client047.action(Machine.Input.RELOAD))ci.setReturnValue(true);}
 @Inject(method="autoReload",at=@At("HEAD"),cancellable=true,remap=false)
 private static void k047Auto(TickEvent.PlayerTickEvent e,CallbackInfo ci){if(Client047.held())ci.cancel();}
}
