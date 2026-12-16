package io.github.connerkward.furcoats;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.context.CommandContext;
import java.util.Collection;
import net.minecraft.commands.CommandBuildContext;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.commands.arguments.item.ItemArgument;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import top.theillusivec4.curios.api.CuriosApi;

/**
 * /furcoats dress &lt;targets&gt; &lt;garment&gt;: put a garment into its Curios slot on any entity that has Curios slots
 * (players, plus the armour stands and mobs listed in data/tradewind_fur_coats/curios/entities). For test worlds and in-game
 * showcase shots on armour stands. Op level 2.
 */
@EventBusSubscriber(modid = FurCoatsMod.MODID)
public final class DressCommand {
    private DressCommand() {}

    @SubscribeEvent
    public static void register(RegisterCommandsEvent e) {
        CommandDispatcher<CommandSourceStack> d = e.getDispatcher();
        CommandBuildContext ctx = e.getBuildContext();
        d.register(Commands.literal("tradewind_fur_coats").requires(s -> s.hasPermission(2))
                .then(Commands.literal("dress").then(Commands.argument("targets", EntityArgument.entities())
                        .then(Commands.argument("garment", ItemArgument.item(ctx)).executes(DressCommand::dress)))));
    }

    private static int dress(CommandContext<CommandSourceStack> c) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        Collection<? extends Entity> targets = EntityArgument.getEntities(c, "targets");
        ItemStack stack = ItemArgument.getItem(c, "garment").createItemStack(1, false);
        String id = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath();
        String kind = FurCoatsMod.GARMENT_KIND.get(id);
        if (kind == null) {
            c.getSource().sendFailure(Component.literal("not a furcoats garment: " + id));
            return 0;
        }
        String slot = kind.equals("shoulder_pelt") || kind.equals("pelt_cloak") ? "back" : "body";
        int n = 0;
        for (Entity t : targets) {
            if (!(t instanceof LivingEntity le)) continue;
            var inv = CuriosApi.getCuriosInventory(le);
            if (inv.isEmpty()) continue;
            var handler = inv.get().getStacksHandler(slot);
            if (handler.isEmpty()) continue;
            handler.get().getStacks().setStackInSlot(0, stack.copy());
            if (!(le instanceof net.minecraft.world.entity.player.Player)) GarmentSync.broadcast(le);  // Curios only syncs players
            n++;
        }
        int done = n;
        c.getSource().sendSuccess(() -> Component.literal("dressed " + done + " entities in " + id + " (" + slot + ")"), true);
        return n;
    }
}
