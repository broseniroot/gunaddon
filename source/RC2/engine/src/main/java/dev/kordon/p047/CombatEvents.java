package dev.kordon.p047;
import java.util.UUID;import com.tacz.guns.entity.EntityKineticBullet;import com.tacz.guns.resource.pojo.data.gun.GunData;import com.tacz.guns.api.item.IGun;import com.tacz.guns.util.EntityUtil;import com.tacz.guns.util.TacHitResult;import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import net.minecraft.server.level.ServerLevel;import net.minecraft.server.level.ServerPlayer;import net.minecraft.world.item.ItemStack;import net.minecraft.world.entity.Entity;import net.minecraft.world.entity.player.Player;import net.minecraft.world.phys.*;import net.minecraft.core.BlockPos;import net.minecraft.core.particles.ParticleTypes;import net.minecraftforge.registries.ForgeRegistries;import net.minecraftforge.eventbus.api.*;import net.minecraftforge.fml.common.Mod;
@Mod.EventBusSubscriber(modid="kordon_precision",bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class CombatEvents {
 @SubscribeEvent(priority=EventPriority.HIGH)public static void damage(EntityHurtByGunEvent.Pre e){if(!(e.getBullet() instanceof Pulse047 q)||e.getHurtEntity()==null)return;var v=e.getHurtEntity();float h=q.getDamage(v.position());float mul=q.mode==Machine.Mode.NEEDLE?Settings.R.headNeedle:q.mode==Machine.Mode.ECHO?Settings.R.headEcho:1f;
  if(q.mode==Machine.Mode.ECLIPSE&&v instanceof Player){h=Math.min(h,q.spent>0?Settings.R.pvpThrough:Settings.R.pvpMax);mul=1;}
  if(q.spent>0)e.setHeadshot(false);
  String id=String.valueOf(ForgeRegistries.ENTITY_TYPES.getKey(v.getType()));if(id.equals("minecraft:ender_dragon")||id.equals("minecraft:wither")||v.getType().is(BOSSES)){h=Math.min(h,Settings.R.bossCap);mul=1;}
  e.setBaseAmount(h);e.setHeadshotMultiplier(mul);}
 private static final net.minecraft.tags.TagKey<net.minecraft.world.entity.EntityType<?>> BOSSES=net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.ENTITY_TYPE,new net.minecraft.resources.ResourceLocation("forge","bosses"));
 @SubscribeEvent public static void after(EntityHurtByGunEvent.Post e){if(!(e.getBullet() instanceof Pulse047 q)||e.getHurtEntity()==null||!q.serial.equals(ItemState.id(q.origin)))return;var pos=e.getHurtEntity().position();double dist=q.start047.distanceTo(pos);var g=Driver.active.get(q.owner047.getUUID());
  if(g!=null&&g.stack==q.origin&&g.m.id.equals(q.serial)){if(g.m.hits<Integer.MAX_VALUE)g.m.hits++;g.m.longest=Math.max(g.m.longest,dist);g.commit(q.world047.getGameTime());}else{var n=q.origin.getOrCreateTagElement(ItemState.DATA);n.putInt("Hits",Math.min(Integer.MAX_VALUE-1,n.getInt("Hits"))+1);n.putDouble("Longest",Math.max(n.getDouble("Longest"),dist));}}
}
