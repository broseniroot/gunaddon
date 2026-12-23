package org.meridian.eclipsefx;

import dev.kordon.p047.Machine;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Decoration of an existing RC3 surface presentation, not a collision listener.
 * Only acts after the original material sound and dust dispatch, on the supplied visible-world position.
 * No prediction, direction solving, targeting, collision, inventory, damage or block changes.
 * Runtime names are Minecraft 1.20.1 Forge production SRG; no ASM rewriting of the base JAR on disk.
 */
@Mixin(targets="dev.kordon.p047.Pulse047",remap=false)
abstract class SurfaceFilm {
    @Shadow @Final Machine.Mode mode;
    @Shadow @Final ServerLevel world047;
    @Unique private int kfx$contactBudget;
    // RC3 emits one material event even for surfaces traversed. Use a diminishing four-contact budget for standard RC3 sequences.
    @Inject(method="effect(Lnet/minecraft/world/phys/Vec3;Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/resources/ResourceLocation;)V",
      at=@At("RETURN"),remap=false,require=1,allow=1)
    private void kfx$surface(Vec3 at, BlockState paint, ResourceLocation ignored, CallbackInfo ci) {
        if (mode!=Machine.Mode.ECLIPSE || kfx$contactBudget >= 4) return;
        int n=kfx$contactBudget++;
        double x=at.f_82479_,y=at.f_82480_+.025,z=at.f_82481_;
        // Particles pick up the actual block texture: white snow, grey stone, etc.
        var grains=new BlockParticleOption(ParticleTypes.f_123794_,paint);
        world047.m_8767_(grains,x,y,z,n==0?4:n==1?2:1,.09,.045,.09,.042);
        var glint=new DustParticleOptions(new Vector3f(.72f,.86f,.97f),.32f);
        world047.m_8767_(glint,x,y+.022,z,n==0?2:1,.082,.039,.082,.018);
    }
}
