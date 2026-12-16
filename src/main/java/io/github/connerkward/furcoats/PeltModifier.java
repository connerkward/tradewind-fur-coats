package io.github.connerkward.furcoats;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import java.util.List;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.animal.Fox;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;
import net.neoforged.neoforge.common.loot.IGlobalLootModifier;
import net.neoforged.neoforge.common.loot.LootModifier;

/**
 * Adds a pelt to the drops of an adult animal. It only ADDS a stack, so no vanilla drop changes (farms are unaffected).
 * Entity ids of mods that are not installed simply never match (optional compat). Data: {"entities": [...], "variant": "snow" (optional, foxes), "pelt": "tradewind_fur_coats:fox_pelt"}.
 */
public class PeltModifier extends LootModifier {
    public static final MapCodec<PeltModifier> CODEC = RecordCodecBuilder.mapCodec(inst -> codecStart(inst).and(inst.group(
            ResourceLocation.CODEC.listOf().fieldOf("entities").forGetter(m -> m.entities),
            Codec.STRING.optionalFieldOf("variant", "").forGetter(m -> m.variant),
            BuiltInRegistries.ITEM.byNameCodec().fieldOf("pelt").forGetter(m -> m.pelt)))
            .apply(inst, PeltModifier::new));

    private final List<ResourceLocation> entities;
    private final String variant;
    private final Item pelt;

    public PeltModifier(LootItemCondition[] conditions, List<ResourceLocation> entities, String variant, Item pelt) {
        super(conditions);
        this.entities = entities;
        this.variant = variant;
        this.pelt = pelt;
    }

    @Override
    protected ObjectArrayList<ItemStack> doApply(ObjectArrayList<ItemStack> loot, LootContext ctx) {
        if (!FurConfig.PELTS_ENABLED.get()) return loot;
        Entity e = ctx.getParamOrNull(LootContextParams.THIS_ENTITY);
        if (!(e instanceof LivingEntity living) || living.isBaby()) return loot;
        if (e instanceof net.minecraft.world.entity.TamableAnimal pet && pet.isTame()) return loot; // no pelts from pets
        if (!ctx.hasParam(LootContextParams.DAMAGE_SOURCE)) return loot;
        if (!entities.contains(BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()))) return loot;
        if (!variant.isEmpty()) {
            if (!(e instanceof Fox fox) || !fox.getVariant().getSerializedName().equals(variant)) return loot;
        }
        int looting = 0;
        if (ctx.getParamOrNull(LootContextParams.ATTACKING_ENTITY) instanceof LivingEntity killer) {
            looting = EnchantmentHelper.getEnchantmentLevel(
                    ctx.getResolver().lookupOrThrow(Registries.ENCHANTMENT).getOrThrow(Enchantments.LOOTING), killer);
        }
        double chance = FurConfig.PELT_CHANCE.get() + looting * FurConfig.LOOTING_BONUS.get();
        if (ctx.getRandom().nextDouble() < chance) loot.add(new ItemStack(pelt));
        return loot;
    }

    @Override
    public MapCodec<? extends IGlobalLootModifier> codec() {
        return CODEC;
    }
}
