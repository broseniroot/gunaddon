package dev.kordon.p047.mix;
import dev.kordon.p047.*;import com.tacz.guns.client.input.ShootKey;
import org.spongepowered.asm.mixin.Mixin;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.*;import net.minecraftforge.event.TickEvent;
@Mixin(value=ShootKey.class,remap=false)
public abstract class ShootInput {
 @Inject(method="autoShoot",at=@At("HEAD"),cancellable=true,remap=false)
 private static void k047Tick(TickEvent.ClientTickEvent e,CallbackInfo ci){if(Client047.held())ci.cancel();}
}
