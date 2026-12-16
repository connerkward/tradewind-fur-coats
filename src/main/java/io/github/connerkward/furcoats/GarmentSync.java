package io.github.connerkward.furcoats;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import top.theillusivec4.curios.api.CuriosApi;

/**
 * Curios only syncs and draws curios for players, so garments put on armour stands and mobs (/furcoats dress) were
 * stored server-side but never reached the client (Conner's 2026-12-14 playtest: "the mobs and armor stands were not
 * wearing any fur"). This sends a non-player entity's body/back garments to players when they start tracking it and
 * whenever it is dressed; FurCoatsClient draws them from {@link #CLIENT}.
 */
public final class GarmentSync {
    private GarmentSync() {}

    /** Client-side: entity id -> {body, back}. Plain data, safe to load on a dedicated server. */
    public static final Map<Integer, ItemStack[]> CLIENT = new ConcurrentHashMap<>();

    public record Payload(int entityId, ItemStack body, ItemStack back) implements CustomPacketPayload {
        public static final Type<Payload> TYPE =
                new Type<>(ResourceLocation.fromNamespaceAndPath(FurCoatsMod.MODID, "garments"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Payload> CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Payload::entityId, ItemStack.OPTIONAL_STREAM_CODEC, Payload::body,
                ItemStack.OPTIONAL_STREAM_CODEC, Payload::back, Payload::new);

        @Override
        public Type<Payload> type() {
            return TYPE;
        }
    }

    static Payload of(LivingEntity e) {
        ItemStack[] s = {ItemStack.EMPTY, ItemStack.EMPTY};
        CuriosApi.getCuriosInventory(e).ifPresent(inv -> {
            inv.getStacksHandler("body").ifPresent(h -> s[0] = h.getStacks().getStackInSlot(0).copy());
            inv.getStacksHandler("back").ifPresent(h -> s[1] = h.getStacks().getStackInSlot(0).copy());
        });
        return new Payload(e.getId(), s[0], s[1]);
    }

    /** After a server-side change (the dress command). */
    static void broadcast(LivingEntity e) {
        PacketDistributor.sendToPlayersTrackingEntity(e, of(e));
    }

    @EventBusSubscriber(modid = FurCoatsMod.MODID, bus = EventBusSubscriber.Bus.MOD)
    public static final class ModEvents {
        @SubscribeEvent
        public static void register(RegisterPayloadHandlersEvent e) {
            e.registrar("1").optional().playToClient(Payload.TYPE, Payload.CODEC, (p, ctx) -> ctx.enqueueWork(() -> {
                if (p.body().isEmpty() && p.back().isEmpty()) CLIENT.remove(p.entityId());
                else CLIENT.put(p.entityId(), new ItemStack[]{p.body(), p.back()});
            }));
        }
    }

    @EventBusSubscriber(modid = FurCoatsMod.MODID)
    public static final class GameEvents {
        @SubscribeEvent
        public static void startTracking(PlayerEvent.StartTracking e) {
            if (e.getTarget() instanceof LivingEntity le && !(le instanceof Player) && e.getEntity() instanceof ServerPlayer sp) {
                Payload p = of(le);
                if (!p.body().isEmpty() || !p.back().isEmpty()) PacketDistributor.sendToPlayer(sp, p);
            }
        }
    }
}
