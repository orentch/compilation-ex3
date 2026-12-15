package ast;

import types.*;

public abstract class AstExp extends AstNode
{
	/***********************************************/
	/* The default semantic action for an AST node */
	/***********************************************/
	public Type semantMe()
	{
		return null;
	}

	/*****************************************************************/
	/* The value of a constant int expression (e.g. 0, -1, (2-3)),   */
	/* or null when the expression is not a compile-time constant.   */
	/* Used for: division by a constant 0, new T[e] with constant    */
	/* e <= 0, and v[e] with constant e < 0.                         */
	/*****************************************************************/
	public Integer constValue()
	{
		return null;
	}
}
