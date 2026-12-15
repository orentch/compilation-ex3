package ast;

import types.*;

import symboltable.*;

public class AstExpNew extends AstExp
{
	public String type;
	public AstExp size;

	public AstExpNew(String type, AstExp size)
	{
		serialNumber = AstNodeSerialNumber.getFresh();
		this.type = type;
		this.size = size;
	}

	@Override
	public Type semantMe()
	{
		SymbolTable st = SymbolTable.getInstance();
		Type t = st.findType(type);

		if (size == null)
		{
			/* new T — only class types can be instantiated without [] */
			if (t == null || !(t instanceof TypeClass))
			{
				throwError();
			}
			return t;
		}
		
		/* new T[e] — T must be a valid non-void element type, size must be int */
		if (!Type.isValidVarType(t))
		{
			throwError();
		}
		Type sizeType = size.semantMe();
		if (sizeType != TypeInt.getInstance())
		{
			throwError();
		}
		/* a constant size must be greater than 0 */
		Integer constSize = size.constValue();
		if (constSize != null && constSize <= 0)
		{
			throwError();
		}
		return new TypeArray(null, t);
	}
}