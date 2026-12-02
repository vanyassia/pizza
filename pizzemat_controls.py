bl_info = {"name":"Пиццемат — панель заказа","author":"Pizza","version":(1,0,0),"blender":(4,3,0),"location":"3D View > Sidebar > Пиццемат","category":"Animation"}
import bpy
from bpy.props import EnumProperty
recipes=[('Маргарита',399),('Пепперони',499),('Четыре сыра',549),('Грибная',499),('С ветчиной',499),('Острая',549)]
def select_recipe(self,context):
    self['Рецепт']=int(self.pizzemat_recipe)
    self.frame_set(1)
class PIZZA_OT_order(bpy.types.Operator):
    bl_idname="pizzemat.order"
    bl_label="Подтвердить оплату и приготовить"
    def execute(self,context):
        scene=context.scene
        scene['Рецепт']=int(scene.pizzemat_recipe)
        scene.frame_set(18)
        if not context.screen.is_animation_playing:
            bpy.ops.screen.animation_play()
        return {'FINISHED'}
class PIZZA_OT_pickup(bpy.types.Operator):
    bl_idname="pizzemat.pickup"
    bl_label="Забрать заказ"
    def execute(self,context):
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        context.scene.frame_set(1)
        return {'FINISHED'}
class PIZZA_PT_terminal(bpy.types.Panel):
    bl_label="Терминал заказа"
    bl_idname="PIZZA_PT_terminal"
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Пиццемат'
    @classmethod
    def poll(cls,context):
        return 'Рецепт' in context.scene
    def draw(self,context):
        s=context.scene
        col=self.layout.column()
        row=col.row()
        row.enabled=s.frame_current<18
        row.prop(s,'pizzemat_recipe',text='')
        order=col.row()
        order.enabled=s.frame_current<18
        order.operator('pizzemat.order')
        stage=max((m for m in s.timeline_markers if m.frame<=s.frame_current),key=lambda m:m.frame,default=None)
        if stage:col.label(text=stage.name)
        pickup=col.row()
        pickup.enabled=s.frame_current>=221
        pickup.operator('pizzemat.pickup')
@bpy.app.handlers.persistent
def hold_ready(s,*args):
    if s.frame_current==s.frame_end and bpy.context.screen and bpy.context.screen.is_animation_playing:
        def stop():
            if bpy.context.screen and bpy.context.screen.is_animation_playing:
                bpy.ops.screen.animation_cancel(restore_frame=False)
                s.frame_set(s.frame_end-1)
        bpy.app.timers.register(stop)
classes=(PIZZA_OT_order,PIZZA_OT_pickup,PIZZA_PT_terminal)
def register():
    for cls in classes:bpy.utils.register_class(cls)
    bpy.types.Scene.pizzemat_recipe=EnumProperty(name='Пицца',items=[(str(i),f'{n} · {p} ₽','') for i,(n,p) in enumerate(recipes)],default='1',update=select_recipe)
    bpy.app.handlers.frame_change_post.append(hold_ready)
def unregister():
    bpy.app.handlers.frame_change_post.remove(hold_ready)
    del bpy.types.Scene.pizzemat_recipe
    for cls in reversed(classes):bpy.utils.unregister_class(cls)
if __name__=='__main__':register()
