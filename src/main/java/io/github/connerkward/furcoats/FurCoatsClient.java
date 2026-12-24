package io.github.connerkward.furcoats;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.client.CuriosRendererRegistry;
import top.theillusivec4.curios.api.client.ICurioRenderer;

/**
 * Renders every garment from assets/tradewind_fur_coats/garments.json (written by tools/gen_garments.py --mod, which also draws
 * the textures and the browser design board from the same numbers). Each kind is a list of boxes
 * [w,h,d, u,v, boxX,boxY,boxZ, pivotX,pivotY,pivotZ, mirror, inflation or [x,y,z]] on a 64x64 texture; a box whose
 * pivot is (-5,2,0) / (5,2,0) rides the right / left arm, every other box rides the body. Inflations are spaced so no
 * face is coplanar with the head, vanilla armour (1.0) or another box, which is what made earlier versions flicker.
 */
@EventBusSubscriber(modid = FurCoatsMod.MODID, value = Dist.CLIENT)
public final class FurCoatsClient {
    private static final Map<String, ModelLayerLocation> LAYERS = new LinkedHashMap<>();
    static {
        for (String kind : FurCoatsMod.GARMENTS.keySet())
            LAYERS.put(kind, new ModelLayerLocation(ResourceLocation.fromNamespaceAndPath(FurCoatsMod.MODID, kind), "main"));
    }

    private FurCoatsClient() {}

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions e) {
        JsonObject all = readGarments();
        LAYERS.forEach((kind, loc) -> e.registerLayerDefinition(loc, () -> createLayer(kind, all.getAsJsonArray(kind))));
    }

    /** Curios draws curios only on players; these renderers get our own layer fed by GarmentSync. */
    @SubscribeEvent
    @SuppressWarnings({"unchecked", "rawtypes"})
    public static void addLayers(EntityRenderersEvent.AddLayers e) {
        for (net.minecraft.world.entity.EntityType<?> type : java.util.List.of(net.minecraft.world.entity.EntityType.ARMOR_STAND,
                net.minecraft.world.entity.EntityType.ZOMBIE, net.minecraft.world.entity.EntityType.ZOMBIFIED_PIGLIN,
                net.minecraft.world.entity.EntityType.PIGLIN)) {
            if (e.getRenderer(type) instanceof net.minecraft.client.renderer.entity.LivingEntityRenderer r
                    && r.getModel() instanceof HumanoidModel) {
                r.addLayer(new MobGarmentLayer(r));
            }
        }
    }

    private static final Map<String, GarmentRenderer> BY_ITEM = new java.util.concurrent.ConcurrentHashMap<>();

    /** Draws the garments GarmentSync received for a non-player entity. */
    private static final class MobGarmentLayer extends net.minecraft.client.renderer.entity.layers.RenderLayer<LivingEntity, HumanoidModel<LivingEntity>> {
        MobGarmentLayer(RenderLayerParent<LivingEntity, HumanoidModel<LivingEntity>> parent) {
            super(parent);
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, LivingEntity entity, float limbSwing,
                float limbSwingAmount, float partialTicks, float ageInTicks, float netHeadYaw, float headPitch) {
            ItemStack[] worn = GarmentSync.CLIENT.get(entity.getId());
            if (worn == null) return;
            for (ItemStack st : worn) {
                if (st.isEmpty()) continue;
                String id = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(st.getItem()).getPath();
                String kind = FurCoatsMod.GARMENT_KIND.get(id);
                if (kind == null) continue;
                GarmentRenderer g = BY_ITEM.computeIfAbsent(id, k -> new GarmentRenderer(LAYERS.get(kind),
                        ResourceLocation.fromNamespaceAndPath(FurCoatsMod.MODID, "textures/entity/" + k + ".png")));
                g.draw(getParentModel(), entity, pose, buffers, light);
            }
        }
    }

    @SubscribeEvent
    public static void setup(FMLClientSetupEvent e) {
        e.enqueueWork(() -> FurCoatsMod.COAT_ITEMS.forEach((id, item) -> {
            ResourceLocation tex = ResourceLocation.fromNamespaceAndPath(FurCoatsMod.MODID, "textures/entity/" + id + ".png");
            ModelLayerLocation layer = LAYERS.get(FurCoatsMod.GARMENT_KIND.get(id));
            CuriosRendererRegistry.register(item.get(), () -> new GarmentRenderer(layer, tex));
        }));
    }

    private static JsonObject readGarments() {
        try (InputStream in = FurCoatsClient.class.getResourceAsStream("/assets/tradewind_fur_coats/garments.json")) {
            if (in == null) throw new IllegalStateException("assets/tradewind_fur_coats/garments.json missing from the jar");
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (java.io.IOException ex) {
            throw new IllegalStateException("cannot read assets/tradewind_fur_coats/garments.json", ex);
        }
    }

    /** True when the Curios back slot (or, for mobs, the synced back stack) holds a shoulder pelt or pelt cloak. */
    static boolean backHasPelt(LivingEntity living) {
        ItemStack back = ItemStack.EMPTY;
        ItemStack[] synced = GarmentSync.CLIENT.get(living.getId());
        if (synced != null) back = synced[1];
        else if (top.theillusivec4.curios.api.CuriosApi.getCuriosInventory(living).isPresent())
            back = top.theillusivec4.curios.api.CuriosApi.getCuriosInventory(living).get().getStacksHandler("back")
                    .map(h -> h.getStacks().getStackInSlot(0)).orElse(ItemStack.EMPTY);
        if (back.isEmpty()) return false;
        String kind = FurCoatsMod.GARMENT_KIND.get(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(back.getItem()).getPath());
        return "shoulder_pelt".equals(kind) || "pelt_cloak".equals(kind);
    }

    static LayerDefinition createLayer(String kind, JsonArray boxes) {
        MeshDefinition mesh = HumanoidModel.createMesh(CubeDeformation.NONE, 0.0F);
        PartDefinition root = mesh.getRoot();
        CubeListBuilder body = CubeListBuilder.create(), right = CubeListBuilder.create(), left = CubeListBuilder.create();
        // the same garment cut to lie under a shoulder pelt or pelt cloak (MM-248, MM-264); see UnderPelt
        CubeListBuilder bodyUnder = CubeListBuilder.create(), rightUnder = CubeListBuilder.create(), leftUnder = CubeListBuilder.create();
        for (JsonElement el : boxes) {
            JsonArray b = el.getAsJsonArray();
            float w = b.get(0).getAsFloat(), h = b.get(1).getAsFloat(), d = b.get(2).getAsFloat();
            int u = b.get(3).getAsInt(), v = b.get(4).getAsInt();
            float bx = b.get(5).getAsFloat(), by = b.get(6).getAsFloat(), bz = b.get(7).getAsFloat();
            float px = b.get(8).getAsFloat();
            boolean mirror = b.get(11).getAsBoolean();
            JsonElement inf = b.get(12);
            CubeDeformation def = inf.isJsonArray()
                    ? new CubeDeformation(inf.getAsJsonArray().get(0).getAsFloat(), inf.getAsJsonArray().get(1).getAsFloat(),
                            inf.getAsJsonArray().get(2).getAsFloat())
                    : new CubeDeformation(inf.getAsFloat());
            (px < -1 ? right : px > 1 ? left : body).texOffs(u, v).mirror(mirror).addBox(bx, by, bz, w, h, d, def);
            float infY = inf.isJsonArray() ? inf.getAsJsonArray().get(1).getAsFloat() : inf.getAsFloat();
            int cut = UnderPelt.cut(px < -1 || px > 1, by + b.get(9).getAsFloat(), h, infY);
            if (cut >= 0 && cut < h) (px < -1 ? rightUnder : px > 1 ? leftUnder : bodyUnder)
                    .texOffs(u, v + cut).mirror(mirror).addBox(bx, by + cut, bz, w, h - cut, d, def);
        }
        root.addOrReplaceChild("head", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);
        twoWays(root.addOrReplaceChild("body", CubeListBuilder.create(), PartPose.ZERO), body, bodyUnder);
        twoWays(root.addOrReplaceChild("right_arm", CubeListBuilder.create(), PartPose.offset(-5.0F, 2.0F, 0.0F)), right, rightUnder);
        twoWays(root.addOrReplaceChild("left_arm", CubeListBuilder.create(), PartPose.offset(5.0F, 2.0F, 0.0F)), left, leftUnder);
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(), PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(), PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 64, 64);
    }

    private static void twoWays(PartDefinition part, CubeListBuilder full, CubeListBuilder under) {
        part.addOrReplaceChild("full", full, PartPose.ZERO);
        part.addOrReplaceChild("under", under, PartPose.ZERO);
    }

    private static final class GarmentRenderer implements ICurioRenderer {
        private final ModelLayerLocation layer;
        private final ResourceLocation texture;
        private final boolean pelt;
        private HumanoidModel<LivingEntity> model;

        GarmentRenderer(ModelLayerLocation layer, ResourceLocation texture) {
            this.layer = layer;
            this.texture = texture;
            this.pelt = layer.getModel().getPath().equals("shoulder_pelt") || layer.getModel().getPath().equals("pelt_cloak");
        }

        @Override
        public <T extends LivingEntity, M extends EntityModel<T>> void render(ItemStack stack, SlotContext slot,
                PoseStack pose, RenderLayerParent<T, M> parent, MultiBufferSource buffers, int light, float limbSwing,
                float limbSwingAmount, float partialTicks, float ageInTicks, float netHeadYaw, float headPitch) {
            if (model == null) model = new HumanoidModel<>(Minecraft.getInstance().getEntityModels().bakeLayer(layer));
            LivingEntity living = slot.entity();
            if (parent.getModel() instanceof HumanoidModel<?> hm) {
                @SuppressWarnings("unchecked")
                HumanoidModel<LivingEntity> src = (HumanoidModel<LivingEntity>) hm;
                src.copyPropertiesTo(model);
            }
            fitUnderPelt(living);
            model.setupAnim(living, limbSwing, limbSwingAmount, ageInTicks, netHeadYaw, headPitch);
            ICurioRenderer.followBodyRotations(living, model);
            VertexConsumer vc = buffers.getBuffer(RenderType.armorCutoutNoCull(texture));
            model.renderToBuffer(pose, vc, light, OverlayTexture.NO_OVERLAY, -1);
        }

        /** MM-248, MM-264: under a shoulder pelt or cloak draw the coat or vest cut to fit, so nothing of it stands above the fur. */
        private void fitUnderPelt(LivingEntity living) {
            boolean under = !pelt && backHasPelt(living);
            for (net.minecraft.client.model.geom.ModelPart p : new net.minecraft.client.model.geom.ModelPart[] {model.body, model.rightArm, model.leftArm}) {
                p.getChild("full").visible = !under;
                p.getChild("under").visible = under;
            }
        }

        /** Mob/armour-stand path: copy the parent's pose (incl. armour-stand poses), no curio follow-rotations. */
        void draw(HumanoidModel<LivingEntity> parentModel, LivingEntity living, PoseStack pose, MultiBufferSource buffers, int light) {
            if (model == null) model = new HumanoidModel<>(Minecraft.getInstance().getEntityModels().bakeLayer(layer));
            parentModel.copyPropertiesTo(model);
            model.head.copyFrom(parentModel.head);
            model.body.copyFrom(parentModel.body);
            model.leftArm.copyFrom(parentModel.leftArm);
            model.rightArm.copyFrom(parentModel.rightArm);
            model.leftLeg.copyFrom(parentModel.leftLeg);
            model.rightLeg.copyFrom(parentModel.rightLeg);
            fitUnderPelt(living);
            VertexConsumer vc = buffers.getBuffer(RenderType.armorCutoutNoCull(texture));
            model.renderToBuffer(pose, vc, light, OverlayTexture.NO_OVERLAY, -1);
        }
    }
}
